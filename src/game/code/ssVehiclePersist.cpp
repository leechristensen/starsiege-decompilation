//
// Vehicle's persistence: the tagged-class registration and the read / write pair.  A module of its own: its static
// initializer and its data (the TaggedClass object, Vehicle's type info, the resource extensions and
// TaggedClass::dump's format) sit apart from the rest of Vehicle's, so it is not part of ssVehicleClass.cpp.
//
#include <grdFile.h>
#include <simAction.h>
#include <ssVehicleClass.h>
#include <weaponArray.h>
#include <streamio.h>
#include <string.h>
#include <ssShapeInstance.h>
#include <ssVehicleDefClasses.h>
#include <ssAiManeuver.h>

//---------------------------------------------------------------------------------------------
// The persistent registration, 'VEHI' (0x49484556) with the second tag 0.  The macro defines getClass and the static
// TaggedClass<Vehicle> t.  Its static initializer constructs the AbstractTaggedClass, stores the TaggedClass, the tag
// and the second tag 0, links it, then convertClassName( "Vehicle" ) on the name.  The single-tag macro is the
// a register-zeroing form.  It sits after write and ahead of read, the position of the initializer in its translation unit.
//---------------------------------------------------------------------------------------------
IMPLEMENT_PERSISTENT_TAG( Vehicle, FOURCC( 'V', 'E', 'H', 'I' ) );


//---------------------------------------------------------------------------------------------
// Vehicle::read.  The whole function.  The signature and return type are argued in the declaration comment in
// inc/ssVehicleClass.h and are not repeated here.
//
//=============================================================================================
// The mirror check -- read against Vehicle::write, item for item
//=============================================================================================
// A field `read` consumes must be a field `write` emits, in the same order and at the same width.  On the
// version-6 path -- the only version Vehicle::write can produce -- every item matches: the base (20 bytes), the
// version byte, the loadout slot's low byte (zero-extended on read), the component count (a local only, never
// stored), the component codes, the three flag bits, the team mask, the name string, the mount type list, the
// position and the heading (locals), the weapon slot count, the weapon group bytes per slot, the material present
// flag, the material name (reallocated), the AI profile, and the vehicle filename (reallocated).
//
// The differences are about the destination, not the wire; each says something the write side alone could not:
//
//   - The loadout slot's low byte is zero-extended on read, so its post-load range is 0..255 and the constructor's
//     -1 can never come back from a file.  inc/ssVehicleLoadout.h says "-1 when absent, as the original ctor leaves
//     it" -- true of the ctor, and a load cannot restore it.
//
//   - Vehicle::write takes the component count from the definition, and read takes it from the stream into a
//     local; neither half touches the slot count field.  A round trip leaves it holding whatever it held, and the
//     count that governs the codes comes from the definition on the way out and from the file on the way in.
//
//   - Vehicle::write reads the stored transform and a heading derived from its first row.  read does not store
//     either back: it reads them into locals, rebuilds a full TMat3F from EulerF( 0, 0, heading ), ORs 2 into its
//     flags word and hands it to this->processEvent as a SimObjectTransformEvent, so the transform is restored
//     through the object's own transform path and not by assignment.  The round trip is lossy: the wire carries
//     ONE angle, so pitch and roll are discarded and a vehicle saved on a slope loads back level.  That is a
//     property of the format, visible only from both halves at once.
//
//=============================================================================================
// The version ladder -- WHAT Vehicle::write cannot show, because it only ever emits 6
//=============================================================================================
//
// Vehicle::write writes a literal 6 and has no branches.  read has SIX gates on the stream's version byte, which
// is why this function is 1,474 bytes against Vehicle::write's 964:
//
//   >= 1   the loadout, flags, team mask, name, mount list, position and heading.  Below it, nothing is read past
//          the version byte.
//   <  4   eight extra dwords, read into ONE local and discarded -- 32 bytes of a retired field set, between the
//          name and the mount list.
//   >= 2   the weapon table AND the material block.
//   >= 6   the weapon slot count exists at all.  On 2..5 the weapon loop is bounded by the component count
//          instead; on 6 it gets its own byte.
//   == 3   ONE more dword, read and discarded.  A band test, spelled as two separate compares of the reloaded
//          byte (`>= 4 skip` then `< 3 skip`), not a range.
//   >= 4   the AI profile.  Below it, the profile is explicitly zeroed -- the one gate with an else arm that
//          writes the object.
//   >= 5   the vehicle filename.
//
// So the version byte is load-bearing in both directions: older versions read MORE at the `< 4` gate and LESS
// at the `>= 4` gate.  Reading the ladder as monotonic gets one of the two wrong.
//
//=============================================================================================
// Six readings a tidier story gets wrong, each re-checked against the bytes
//=============================================================================================
//
// 1.  The version byte is signed, and is re-read from memory at every gate; it is never cached across blocks.
//     Because it is signed, a byte of 0x80..0xff is negative and fails the `>= 1` gate, so the entire body is
//     skipped.  Reading it as `UInt8` -- the natural choice for a version -- silently turns those 128 values into
//     the highest versions instead of the lowest.
//
// 2.  The component-code loop's bound is reloaded every iteration and is also signed.  That gives a maximum of 127
//     entries * 2 bytes = 254 bytes written into the code array, from a count the FILE chooses, with no bound
//     check against anything.  Reproduced with the original arithmetic rather than clamped; a clamp here would
//     be a repair, not a transcription.
//
// 3.  The two delete[] sites have opposite policies, and both are unguarded.  The material name is freed only
//     inside `flag != 0 && len != 0`: a false flag or a zero length leaves the OLD pointer in place, untouched.
//     The vehicle filename is freed and nulled unconditionally the moment version >= 5, before the length is even
//     read: a zero length leaves the field NULL.  A tidier account makes them uniform and is wrong in one
//     direction or the other.  Neither is null-tested before the free -- the same reading Vehicle::onRemove
//     already recorded for this class's two deletes.
//
// 4.  Not one stream read is checked.  Over forty calls through the stream's virtual read, and every return value
//     is discarded, including the two body reads that fill freshly allocated buffers.  The only status test in
//     the function is the single getStatus() at the very end.  A truncated stream therefore runs the whole ladder
//     on stale stack bytes and reports ReadError once at the end -- after the material name and the vehicle
//     filename have already been reallocated.
//
// 5.  The event's vtable is written three times into the same slot, and the first store is dead: the next store
//     overwrites it with nothing in between.  That is an inlined three-LEVEL constructor chain, not redundancy;
//     collapsing it to one assignment loses the fact that three classes are involved.
//
// 6.  The base's error is forwarded unexamined, exactly as in Vehicle::write: the epilogue is reached with the
//     base's result intact, so read can return OpenBlockError or UnregisteredClassError -- values its own tail
//     never produces.
//
// 7.  ONE `bool inGroup` for all six group bytes.  Each byte is read into its own UInt8, converted into the one
//     function-level flag before the group is fetched, and the flag is what setSlot gets.  Its twelve loop
//     mentions outweigh `this`, which is why the original code keeps `this` in a stack slot and reloads it at
//     every use, with the stream and `version` sharing registers with the flag and the first loop's counter; the
//     two later loops' counters stay in their slots.
//
//@WRITTEN 0x00482994 Vehicle::read
Persistent::Base::Error Vehicle::read( StreamIO &sio, int version, int user )
{
   // The base read: 4 + 4 + 12 == 20 bytes, the same 20 Vehicle::write's base emits and the same 20
   // inc/ssVehicleLoadout.h decodes from the .fvh files.  `version` and `user` are forwarded here and never
   // consulted again -- see the declaration comment.
   Error error = Parent::read( sio, version, user );
   if( error )
      return error;

   // The version byte, stream offset 20.  Int8, not UInt8 -- (1).
   Int8 verByte;
   sio.read( &verByte );

   Int8 componentCount = 0;                             // pre-zeroed before the gate

   if( verByte >= 1 )
   {
      // The definition id, stream offset 21, zero-extended.  The same byte
      // local then carries the three ghost flags.
      UInt8 b;
      sio.read( &b );
      definitionId = b;

      // The component count, stream offset 22, then the codes, TWO bytes
      // EACH,.  The bound is reloaded and sign-extended every iteration -- (2).
      sio.read( &componentCount );
      for( Int32 i = 0; i < componentCount; i++ )
         sio.read( &mountState.mountCodes[ i ] );

      // Three ghost flags back into the state word, one byte each, bits
      // 0x10, 0x20 and 0x40 -- exactly the three Vehicle::write emits, in the same order.  A zero
      // byte clears the bit.
      sio.read( &b );
      vehicleStateFlags.set( SS_VEHICLE_STATE_AIM_DRIVEN, b != 0 );
      sio.read( &b );
      vehicleStateFlags.set( SS_VEHICLE_STATE_SELECTION_TRACKED, b != 0 );
      sio.read( &b );
      vehicleStateFlags.set( SS_VEHICLE_STATE_POWER_ON_AT_STARTUP, b != 0 );

      // The team mask, FOUR bytes, straight into its member; then the name,
      // whose return value is discarded -- see #4.
      sio.read( &team );
      sio.readCharString( &objName );

      // Eight dwords read and discarded when the version is below 4, all
      // into the same local.  A retired field set, between the name and the mount-type list.
      if( verByte < 4 )
      {
         UInt32 discard;
         sio.read( &discard );
         sio.read( &discard );
         sio.read( &discard );
         sio.read( &discard );
         sio.read( &discard );
         sio.read( &discard );
         sio.read( &discard );
         sio.read( &discard );
      }

      // The mount-type list, back into the loadout.
      weaponArray->unpackMountTypeList( &sio );

      // Twelve bytes of position and FOUR of heading, rebuilt into a
      // transform and handed to processEvent as a SimObjectTransformEvent (type 0x405).  Neither is
      // stored on `this`.  Vehicle::write's heading extraction
      // is this function's exact inverse on the one angle the format carries.
      Point3F pos;
      float heading;
      sio.read( 12, &pos );
      sio.read( &heading );

      EulerF angles( 0.0f, 0.0f, heading );
      TMat3F placement;
      placement.p = pos;
      angles.makeMatrix( &placement );
      placement.flags |= 2;                             // TMat3F's translation flag

      SimObjectTransformEvent event;
      event.tmat = placement;
      processEvent( &event );
   }

   // One length serves both name blocks below.
   Int32 len;
   bool inGroup;                                        // one flag for all six group bytes, set before the group is fetched

   // The second gate, on the reloaded byte -- (1).
   if( verByte >= 2 )
   {
      // Versions 2..5 walk the component count; version 6 reads its own slot count.  Slot-major, group 0, 1, 2 for each
      // slot, matching Vehicle::write.  Each byte has a local of its own and there is no null test on the array.
      if( verByte < 6 )
      {
         for( Int32 i = 0; i < componentCount; i++ )
         {
            UInt8 inFirst = 0;
            sio.read( &inFirst );
            inGroup = inFirst;
            weaponArray->getWeaponGroup( 0 )->setSlot( i, inGroup );
            UInt8 inSecond = 0;
            sio.read( &inSecond );
            inGroup = inSecond;
            weaponArray->getWeaponGroup( 1 )->setSlot( i, inGroup );
            UInt8 inThird = 0;
            sio.read( &inThird );
            inGroup = inThird;
            weaponArray->getWeaponGroup( 2 )->setSlot( i, inGroup );
         }
      }
      else
      {
         Int8 slotCount;
         sio.read( &slotCount );
         for( Int32 i = 0; i < slotCount; i++ )
         {
            UInt8 inFirst = 0;
            sio.read( &inFirst );
            inGroup = inFirst;
            weaponArray->getWeaponGroup( 0 )->setSlot( i, inGroup );
            UInt8 inSecond = 0;
            sio.read( &inSecond );
            inGroup = inSecond;
            weaponArray->getWeaponGroup( 1 )->setSlot( i, inGroup );
            UInt8 inThird = 0;
            sio.read( &inThird );
            inGroup = inThird;
            weaponArray->getWeaponGroup( 2 )->setSlot( i, inGroup );
         }
      }

      // The material name block -> its member: a presence byte, then a FOUR-byte length.
      // The old pointer is freed only when a non-empty name follows -- see #3.
      bool present;
      sio.read( &present );
      if( present )
      {
         sio.read( &len );
         if( len != 0 )
         {
            delete [] skinName;
            skinName = new char[ len + 1 ];
            sio.read( len, skinName );
            skinName[ len ] = 0;
         }
      }
   }

   // Exactly version 3 reads one more dword and discards it.
   if( verByte < 4 && verByte >= 3 )
   {
      UInt32 discard;
      sio.read( &discard );
   }

   // The AI profile.  The only gate with an else arm that writes the
   // OBJECT: below version 4 the field is zeroed rather than left alone.
   if( verByte >= 4 )
      sio.read( &aiProfileId );
   else
      aiProfileId = 0;

   // The vehicle filename.  The old pointer is freed and nulled
   // Before the length is read, unconditionally -- the opposite policy to the material name block above.  See #3.
   if( verByte >= 5 )
   {
      delete [] vehicleFileName;
      vehicleFileName = 0;

      sio.read( &len );
      if( len != 0 )
      {
         vehicleFileName = new char[ len + 1 ];
         sio.read( len, vehicleFileName );
         vehicleFileName[ len ] = 0;
      }
   }

   // The same getStatus test as Vehicle::write's, choosing 3 instead of 4.
   return ( sio.getStatus() == STRM_OK ) ? Ok : ReadError;
}


//---------------------------------------------------------------------------------------------

//---------------------------------------------------------------------------------------------
//---------------------------------------------------------------------------------------------
//@WRITTEN 0x00482f58 Vehicle::write
Persistent::Base::Error Vehicle::write( StreamIO &sio, int version, int user )
{
   // Save bit 2 of the net flags and clear it, before the base call.
   bool wasDirty = netFlags.test( 2 );
   netFlags.clear( 2 );

   // The base write.  Its error is forwarded unexamined;
   // the dirty bit is NOT restored on that path.
   Persistent::Base::Error err = Parent::write( sio, version, user );
   if( err != Persistent::Base::Ok )
      return err;

   sio.write( (UInt8) 6 );
   sio.write( (UInt8) definitionId );               // one byte out of a dword field

   // The mount count of the definition, kept as an Int32 for the loop
   // below and written as its low byte.
   Int32 mountCount = ssVehicleDefRecord( definitionId )->mountPointDefinitions.size();
   sio.write( (UInt8) mountCount );

   // The component codes, two bytes each, walked from the component array.
   Int32 i;
   for( i = 0; i < mountCount; i++ )
      sio.write( mountState.mountCodes[ i ] );

   // Three ghost flags out of the state word, one byte each.
   sio.write( (bool) vehicleStateFlags.test( SS_VEHICLE_STATE_AIM_DRIVEN ) );
   sio.write( (bool) vehicleStateFlags.test( SS_VEHICLE_STATE_SELECTION_TRACKED ) );
   sio.write( (bool) vehicleStateFlags.test( SS_VEHICLE_STATE_POWER_ON_AT_STARTUP ) );

   sio.write( team );                               // the team mask, FOUR bytes
   sio.writeCharString( objName );
   weaponArray->packMountTypeList( &sio );
   sio.write( 12, &publishedTransform.p );
   float heading = computeHeadingFromVector( &publishedTransform );
   sio.write( heading );
   sio.write( (UInt8) weaponArray->mounts.size() );

   // The weapon group table: group 0, 1, 2 for each slot.
   for( i = 0; weaponArray->mounts.size() > i; i++ )
   {
      sio.write( weaponArray->getWeaponGroup( 0 )->getSlot( i ) );
      sio.write( weaponArray->getWeaponGroup( 1 )->getSlot( i ) );
      sio.write( weaponArray->getWeaponGroup( 2 )->getSlot( i ) );
   }

   // The material name block.  The flag, in the original's own branch
   // order; the same texture-override test is evaluated a second time below.
   bool present = skinName != 0 || ( esShapeInstance != 0 && esShapeInstance->shapeHasTextureOverride() );
   sio.write( present );
   Int32 len;
   if( present )
   {
      char buf[ 256 ];
      if( esShapeInstance != 0 && esShapeInstance->shapeHasTextureOverride() )
         esShapeInstance->shapeCopyWildcardTextureName( buf );
      else
         strcpy( buf, skinName );
      len = strlen( buf );
      sio.write( len );
      sio.write( len, buf );
   }

   sio.write( aiProfileId );                        // the AI profile, four bytes
   if( wasDirty )
      netFlags.set( 2 );                            // restored HERE, before the file name

   // The vehicle file name: a four-byte length, then the characters.
   len = vehicleFileName ? strlen( vehicleFileName ) : 0;
   sio.write( len );
   if( len )
      sio.write( len, vehicleFileName );

   // sio->vtbl[0] is StreamIO::getStatus; non-zero becomes WriteError.
   return ( sio.getStatus() == STRM_OK ) ? Persistent::Base::Ok : Persistent::Base::WriteError;
}


