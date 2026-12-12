//
// ssVehicleNet.cpp -- Vehicle::packUpdate / unpackUpdate and the control-axis codec.
//
#include <ssSubsystemQueries.h>      // the header statics lead the module, in the original order
#include <ssControlAxisQueries.h>
#include <ssSensorQueries.h>
#include <ssRunTimer.h>
#include <herc.h>
#include <weaponArray.h>
#include <simGame.h>
#include <ssExplode.h>
#include <netGhostManager.h>
#include <ssVehiclePack.h>
#include <ssPartDestruction.h>
#include <ssHudManager.h>

// Original component-loss caller role; the sample's content name is unknown.
#define SS_GHOST_COMPONENT_LOSS_SOUND_ID 0x000706f4UL
// Original shield-loss caller role; the sample's content name is unknown.
#define SS_GHOST_SHIELD_LOSS_SOUND_ID 0x000706ebUL


#include <campaignState.h>

// Nested readers of the ghost record, defined in ssVehicleGhost.cpp.

// _ftol: Borland's __ftol truncates toward zero; the cast emits the same call.
static inline Int32 sFtol( long double v ) { return (Int32) v; }


// Writes the three impactDirection components as sign flags, per axis one flag or two, the second
// inside the first: flag 1 is fabs(v) >= 0.5f; when it is set, flag 2 is v > 0.0f on the raw
// signed value. The thresholds differ (>= against >), so reading it as one threshold applied
// twice would make every deflected axis arrive positive. A NaN axis writes a clear magnitude flag
// and no sign bit. Three bits when no axis is deflected, six when all three are.
//@WRITTEN 0x00480810 Vehicle::packAxisSignFlags
void Vehicle::packAxisSignFlags( BitStream *bs )
{
   if( bs->writeFlag( fabs( impactDirection.x ) >= 0.5f ) )
      bs->writeFlag( impactDirection.x > 0.0f );
   if( bs->writeFlag( fabs( impactDirection.y ) >= 0.5f ) )
      bs->writeFlag( impactDirection.y > 0.0f );
   if( bs->writeFlag( fabs( impactDirection.z ) >= 0.5f ) )
      bs->writeFlag( impactDirection.z > 0.0f );
}


// The reader of packAxisSignFlags: clears the three impactDirection components, then per axis an
// outer flag and, inside it, a sign flag; at most six bits, a clear outer flag costing one. The
// axis is ternary on the wire (-1.0f, 0.0f or +1.0f): a deflection under half becomes zero on the
// far side, which is why the writer's threshold is a constant.
//@WRITTEN 0x00480900 Vehicle::unpackImpulseOrClear
void Vehicle::unpackImpulseOrClear( BitStream *bs )
{
   Point3F *direction = &impactDirection;
   direction->x = 0.0f;
   direction->y = 0.0f;
   direction->z = 0.0f;
   if( bs->readFlag() )
      impactDirection.x = bs->readFlag() ? 1 : -1;
   if( bs->readFlag() )
      impactDirection.y = bs->readFlag() ? 1 : -1;
   if( bs->readFlag() )
      impactDirection.z = bs->readFlag() ? 1 : -1;
}


//@WRITTEN 0x00480abc Vehicle::packUpdate
DWORD Vehicle::packUpdate( Net::GhostManager *gm, DWORD mask, BitStream *bs )
{
   UInt32 ret = 0;

   // Bit 1 of the vehicle state flags = ( the receiving client owns this vehicle ), then bit 2 =
   // bit 1. The rest of the record branches on bit 2.
   {
      vehicleStateFlags.set( 2, (Int32) gm->getOwner()->getId() == ownerClientId );
      vehicleStateFlags.set( 4, testGhostBit( 2 ) );
   }

   if( mask & NetMaskInitial )
   {
      bs->writeFlag( testGhostBit( 4 ) );
      bs->writeFlag( isCampaignSquadMate );
      bs->write( 4, &ownerClientId );
      bs->write( 4, &definitionId );

      mask &= ~NetMaskCommon;
      mask &= ~NetMaskDamageState;
      mask &= ~NetMaskRegionStates;
      mask &= ~NetMaskRegionDrain;
      mask &= ~NetMaskMountState;
      mask &= ~NetMaskPartDamage;
      mask &= ~NetMaskShield;
      mask &= ~NetMaskTargetAndMode;
      mask &= ~NetMaskMountFlag0;
      mask &= ~NetMaskMountFlag1;
      mask &= ~NetMaskMountFlag2;
      mask &= ~NetMaskMountFlag3;
      mask &= ~NetMaskMountFlag4;
      mask &= ~NetMaskMountFlag5;
      mask &= ~NetMaskMountFlag6;
      mask &= ~NetMaskMountFlag7;
      mask &= ~NetMaskAnimationThreads;
      ret |= NetMaskCommon;
      ret |= NetMaskDamageState;
      ret |= NetMaskRegionStates;
      ret |= NetMaskMountState;
      ret |= NetMaskAnimationThreads;
      if( testGhostBit( 4 ) )
      {
         ret |= NetMaskPartDamage;
         ret |= NetMaskShield;
      }

      for( Int32 i = 0; i < mountState.mountPointSlots.size(); i++ )
         bs->writeInt( mountState.mountPointSlots[ i ].code, 10 );

      const Int32 slots = weaponArray->mounts.size();
      bs->writeInt( slots, 4 );
      for( Int32 i = 0; i < slots; i++ )
      {
         // The array is re-read each time and the three groups are written out, not looped.
         const Weapon *item = weaponArray->itemAt( i );
         if( item )
         {
            bs->writeFlag( weaponArray->getWeaponGroup( 0 )->getSlot( i ) );
            bs->writeFlag( weaponArray->getWeaponGroup( 1 )->getSlot( i ) );
            bs->writeFlag( weaponArray->getWeaponGroup( 2 )->getSlot( i ) );
         }
         else
            bs->writeInt( 0, 3 );
      }

      // The name block: the selected campaign pilot's name, length-prefixed with a raw dword.
      CampaignState *pilot = pilotRecord;
      if( pilot && pilot->name )
      {
         Int32 len = (Int32) strlen( pilot->name );
         bs->write( len );
         if( len > 0 )
            bs->write( len, pilotRecord->name );
      }
      else
      {
         bs->write( (Int32) 0 );
      }

      // The destroyed region codes in [lo, lo + n - 1], collected from the Damage into an
      // unbounded Vector<int> (block size 5), then the run. The base is re-read for each write.
      // Reader: the create tail of unpackUpdate.
      Vector<int> codes( 5 );
      esDamageRecord.collectEntriesInCodeRange( firstDamageRegion,
                                                firstDamageRegion + damageRegionCount - 1, &codes );
      if( bs->writeFlag( codes.size() != 0 ) )
      {
         bs->writeInt( codes.size(), 5 );
         bs->writeInt( firstDamageRegion, 7 );
         for( Int32 i = 0; i < codes.size(); i++ )
            bs->writeInt( codes[ i ] - firstDamageRegion, 5 );
      }
   }
   else
   {
      bs->writeFlag( testStatusFlag( 0x10 ) );
      bs->writeFlag( testStatusFlag( 0x20 ) );
      bs->writeFlag( testStatusFlag( 0x02 ) );
   }

   // Common part.
   if( bs->writeFlag( ( mask & NetMaskCommon ) != 0 ) )
   {
      bs->writeInt( team, 4 );
      // A name follows when a skin name is set or the shape instance has a texture the skin
      // replaced; the name is then the skin's, or else the wildcard-matched texture name copied
      // into a stack buffer.
      ESShapeInstance *shape;                                             // loaded only when the skin name is clear
      if( bs->writeFlag( skinName != 0 || ( ( shape = esShapeInstance ) != 0 && shape->shapeHasTextureOverride() ) ) )
      {
         if( skinName )
            bs->writeString( skinName );
         else
         {
            char wildcardName[ 256 ];
            esShapeInstance->shapeCopyWildcardTextureName( wildcardName );
            bs->writeString( wildcardName );
         }
      }
   }

   bs->writeFlag( testStatusFlag( 0x800 ) );
   bs->writeFlag( testStatusFlag( 0x40 ) );
   if( bs->writeFlag( ( mask & ( NetMaskMountState | NetMaskPartDamage ) ) != 0 ) )
      weaponArray->packMountStateBytes( bs );

   if( testGhostBit( 4 ) )
   {
      // A flag( mask & NetMaskReactorCharge ), then 7 bits of ( Int32 )( level * 126.0f + 0.5f ).
      reactorState.packChargeLevelIfFlagged( gm, mask, bs );
      if( bs->writeFlag( ( mask & NetMaskDamageState ) != 0 ) )
         esDamageRecord.packObjectState( bs );
      if( bs->writeFlag( ( mask & NetMaskPartDamage ) != 0 ) )
         weaponArray->packPartDamageValues( bs );
      if( bs->writeFlag( ( mask & NetMaskAxisSigns ) != 0 ) )
         packAxisSignFlags( bs );
      if( bs->writeFlag( ( mask & NetMaskTargetAndMode ) != 0 ) )
         packTargetIdAndMode( bs );
      if( mask & NetMaskShield )
      {
         // The three latches (dirty, blendValid, clampDirty, in that order) are set from one value.
         SSShieldRecord *rec = &shieldRecord;
         UInt8 on = 1;
         rec->dirty = on;
         rec->blendValid = on;
         rec->clampDirty = on;
      }
      if( ( mountState.mountedTypeBytes[ 1 ] & 0x20 ) || ( mask & NetMaskInitial ) )
         shieldRecord.packOptionalQuantizedFields( bs, 4, 7, 5 );
      else
         shieldRecord.packOptionalQuantizedFields( bs, 0, 7, 0 );
      bs->writeFlag( (bool &) turbineBoostRecord.boostActive );
      bs->writeFloat( controlInputScale, 3 );
      // packWeaponGroups writes to the demo recorder's stream, never this one.
      if( demoRecordingActive )
         packWeaponGroups();
   }
   else
   {
      bs->writeFlag( ssEcmEnabledAndPositive( &ecmRecord ) );
      bs->writeFlag( ssThermalEnabledAndPositive( &thermalRecord ) );
      bs->writeFlag( shieldRecord.fraction() > 0.4f );
      const bool drain = ( ( mask & NetMaskRegionStates ) && touchListHasType( (Int32) gm->getOwner()->getId() ) ) ||
                         ( mask & NetMaskRegionDrain ) != 0;
      if( bs->writeFlag( drain ) )
         esDamageRecord.packMountDrainTotal( bs );
      if( bs->writeFlag( ( mask & NetMaskMountFlags ) != 0 ) )
         for( Int32 i = 0; i < weaponArray->mounts.size(); i++ )
            bs->writeFlag( ( mask & ( (UInt32) NetMaskMountFlag0 << i ) ) != 0 );
   }

   // Both arms join here.
   if( bs->writeFlag( getType() & 0x4000000 ) )
   {
      Int32 typeField = ( type.mask() >> 27 ) & 3;
      bs->writeInt( typeField, 2 );
   }

   if( bs->writeFlag( destructionState != 0 ) )
      if( bs->writeFlag( destructionRegionId >= 0 ) )
      {
         bs->writeInt( destructionRegionId - firstDamageRegion, 5 );
         // Unrolled: three impulse components (10 bits, scale 0.1f), then three point components
         // (8 bits, scale 10.0f).
         bs->writeSignedInt( sFtol( (long double) destructionImpulse.x * SS_DESTRUCTION_IMPULSE_ENCODE_SCALE ), SS_DESTRUCTION_IMPULSE_WIRE_BITS );
         bs->writeSignedInt( sFtol( (long double) destructionImpulse.y * SS_DESTRUCTION_IMPULSE_ENCODE_SCALE ), SS_DESTRUCTION_IMPULSE_WIRE_BITS );
         bs->writeSignedInt( sFtol( (long double) destructionImpulse.z * SS_DESTRUCTION_IMPULSE_ENCODE_SCALE ), SS_DESTRUCTION_IMPULSE_WIRE_BITS );
         bs->writeSignedInt( sFtol( (long double) destructionImpulsePoint.x * SS_DESTRUCTION_POINT_ENCODE_SCALE ), SS_DESTRUCTION_POINT_WIRE_BITS );
         bs->writeSignedInt( sFtol( (long double) destructionImpulsePoint.y * SS_DESTRUCTION_POINT_ENCODE_SCALE ), SS_DESTRUCTION_POINT_WIRE_BITS );
         bs->writeSignedInt( sFtol( (long double) destructionImpulsePoint.z * SS_DESTRUCTION_POINT_ENCODE_SCALE ), SS_DESTRUCTION_POINT_WIRE_BITS );
         bs->writeFlag( testGhostBit( 0x800 ) );
      }

   if( bs->writeFlag( ( mask & NetMaskAnimationThreads ) != 0 ) )
   {
      bs->writeInt( animationThreads.size(), 4 );
      for( Int32 i = 0; i < animationThreads.size(); i++ )
      {
         bs->writeInt( animationThreads[ i ].seq, 4 );
         bs->writeFlag( animationThreads[ i ].thread->getTimeScale() > 0.0f );
      }
   }
   return ret;
}

// The record has two wire shapes and nothing on the wire says which is coming: a vehicle with no
// manager yet reads a create (the full state, then the common tail), one with a manager reads an
// update (a three-flag prologue, then the common tail). Always taking the create path would
// consume fields an update never sent and break on the second update of every vehicle.
// The two shield/component sounds are Sfx::Manager::Play; a hand-expanded find/play put the
// lookup's temporaries in each other's slots. One uninitialised, never-used `bool` after the
// reactor-bit store gives the frame its unreferenced byte above set()'s parameter (an
// initialised copy is stored; no other form gives the byte).
//@WRITTEN 0x00481368 Vehicle::unpackUpdate
void Vehicle::unpackUpdate( Net::GhostManager *gm, BitStream *bs )
{
   if( manager == 0 )
   {
      // Create.
      vehicleStateFlags.set( SS_VEHICLE_STATE_LOCALLY_OWNED, bs->readFlag() );
                                                         // bit, and one of its tests selects a
                                                         // whole encoding
      bool squadMate = bs->readFlag();
      isCampaignSquadMate = squadMate;

      bs->read( sizeof( ownerClientId ), &ownerClientId );
      bs->read( sizeof( definitionId ), &definitionId );

      // The run's length comes from the original data: the vehicle definition's mount-point count.
      // The wire format is not self-describing, so a reader holding a different definition table
      // reads a different number of fields. The record is not tested for null.
      const Int32 nMounts = ssVehicleDefRecord( definitionId )->mountPointDefinitions.size();
      // The mount codes are stored (10 bits each): the client ghost's registration runs on the
      // server's loadout. The array holds 12 words and the loop has no bound.
      Int32 mount;
      for( mount = 0; mount < nMounts; mount++ )
         mountState.mountCodes[ mount ] = (UInt16) bs->readInt( 10 );

      const Int32 groups = bs->readInt( 4 );
      for( mount = 0; mount < groups; mount++ )
      {
         // The three groups are three statements, the group fetched before its flag is read.
         weaponArray->getWeaponGroup( 0 )->setSlot( mount, bs->readFlag() );
         weaponArray->getWeaponGroup( 1 )->setSlot( mount, bs->readFlag() );
         weaponArray->getWeaponGroup( 2 )->setSlot( mount, bs->readFlag() );
      }

      Int32 blobLen;
      bs->read( sizeof( blobLen ), &blobLen );
      if( blobLen > 0 )
      {
         createDisplayName = new char[ blobLen + 1 ];
         bs->read( blobLen, createDisplayName );
         createDisplayName[ blobLen ] = 0;
      }

      if( bs->readFlag() )
      {
         const Int32 n    = bs->readInt( 5 );
         const Int32 base = bs->readInt( 7 );
         destroyedPartCodes = new Int32[ n + 1 ];
         destroyedPartCodes[ 0 ] = n;
         for( Int32 i = 0; i < n; i++ )
            destroyedPartCodes[ i + 1 ] = bs->readInt( 5 ) + base;
      }
   }
   else
   {
      // Update.
      statusFlags.set( 0x10, bs->readFlag() );

      setEffectFlagAndPlay( bs->readFlag() );

      setStatusFlag( 0x2, bs->readFlag() );
   }


   // Common part.
   if( bs->readFlag() )
   {
      // The team is read here, in the middle of the parent's tail, because the bit sits there on
      // the wire.
      team = (UInt8) bs->readInt( 4 );

      char nameBuf[ 32 ];
      nameBuf[ 0 ] = 0;
      if( bs->readFlag() )
         bs->readString( nameBuf );

      if( esShapeInstance )
      {
         esShapeInstance->buildMaterialWildcard( vehicleDefinition->tag );
         esShapeInstance->loadSkinMaterials( nameBuf, SimResource::get( manager ) );
         esShapeInstance->selectSkinMaterialsRecursive();
      }

      // The owned name is replaced even when the flag was clear: the delete, then strnew( nameBuf ).
      delete [] skinName;
      skinName = strnew( nameBuf );
   }

   // Bit 11 is replaced on both create and update.
   statusFlags.set( 1u << 11, bs->readFlag() );

   // The flag is read here, but the branch below tests the vehicle's own state bit (the one the
   // create arm stored), not this flag. The writer branches the same way, on its own state.
   const bool wireFlag = bs->readFlag();
   UInt8 shieldWasEnabled = 0;

   if( isLocallyOwned() )
   {
      // The reactor latch: the virtual setReactorLatch stores the wire flag into the status bit
      // and the latch byte. Without this call a ghost's latch byte stays whatever the constructor
      // left, and handleVehicleControlAxisEvent, which tests that byte before any speed or yaw
      // axis, ignores the ghost's own input. When the latch is still clear, the speed axis is
      // jumped to 0 with a 0.25 dead zone.
      setReactorLatch( wireFlag );
      if( !reactorState.rechargeEnabled && controlAxes[ 1 ] )
         controlAxes[ 1 ]->start( 0.0f, 0.25f );

      // One loadout, and only when the stream flag is set. The two calls are the arms of an inner
      // test on local state, which consumes nothing; both sit inside the stream flag, so the 8
      // bits are not unconditional. Vehicle::packUpdate agrees: its flag gates a single 8-bit
      // write.
      {
                  if( bs->readFlag() )
         {
            // Neither arm tests the array.
            Weapon *selected = weaponArray->getSelectedWeapon();
            if( selected )
            {
               weaponArray->unpackWeaponLoadout( bs );
               if( !weaponArray->getSelectedWeapon() )
                  weaponArray->cycleWeaponInGroup();
               if( !weaponArray->getSelectedWeapon() )
               {
                  selected = 0;
                  weaponArray->selectFirstAvailableWeapon();
               }
            }
            else
               weaponArray->unpackWeaponLoadout( bs );
         }
      }

      reactorState.unpackOptionalIntField( gm, bs, manager == 0 );

      if( bs->readFlag() )
      {
         // The same latch initSpawnedVehicle sets; stored before the table is read.
         latchedFlagByte = 1;

         esDamageRecord.unpackObjectState( bs );

         // The walk is called with a null event; the test is on its result (the destroyed-entry
         // queue is not empty), not on a stream flag.
         if( areaRunPartDestructionWalk( 0 ) )
         {
            // No null test on the manager (a create record has none).
            SimGui::HudManager *hud = dynamic_cast<SimGui::HudManager *>( manager->findObject( HudManagerId ) );
            if( hud )
               SimGui::refreshHudElementsInGroup( hud, 6 );
         }
      }

      {
                  if( bs->readFlag() )
            weaponArray->unpackPartDamageValues( bs );
      }

      {
                  // The axis-sign section, the reader half of packAxisSignFlags.
         if( bs->readFlag() )
            unpackImpulseOrClear( bs );
      }

      {
                  // The target-id section, whose writer gates packTargetIdAndMode; the two reader
         // sections sit in the writer's order.
         if( bs->readFlag() )
         {
            unpackFlaggedIntField( bs );
         }
      }

      // Width zero means absent. The reader takes the wide form (4,5,7) when the mounted-type
      // byte has bit 0x20 set or there is no manager, else (0,0,7); the writer tests the same
      // byte first. So an update can carry the wide form. The byte is filled from the loadout
      // slots' type bits during the ghost's registration, before its first update.
      shieldWasEnabled = shieldRecord.enabled;

      if( ( mountState.mountedTypeBytes[ 1 ] & 0x20 ) || manager == 0 )
         shieldRecord.unpackOptionalQuantizedFieldsToShield( bs, 4, 7, 5 );
      else
         shieldRecord.unpackOptionalQuantizedFieldsToShield( bs, 0, 7, 0 );

      // A flag passed straight to a setter, never tested itself.
      const bool oldBoostActive = turbineBoostRecord.boostActive;
      turbineBoostRecord.setActiveGuarded( bs->readFlag() );
      if( turbineBoostRecord.boostActive != oldBoostActive && manager )
      {
         if( turbineBoostRecord.boostActive )
         {
            if( mountState.mountedTypeBytes[ 2 ] & 0x04 )
               Sfx::Manager::Play( manager, IDSFX_ROCKET_BOOST_ON );
            else if( mountState.mountedTypeBytes[ 2 ] & 0x01 )
               Sfx::Manager::Play( manager, IDSFX_TURBINE_BOOST_ON );
         }
         commandFlags.set( SS_VEHICLE_COMMAND_TURBINE_BOOST_ON, turbineBoostRecord.boostActive );
      }

      // The true arm ends here: it reads this float and skips the else arm below.
      controlInputScale = bs->readFloat( 3 );
   }
   else
   {
      // The else arm. The reactor bit is stored without the latch byte: the true arm calls
      // setReactorLatch, which also writes the byte, while this arm writes only the bit, so the
      // two can disagree on a record whose state bit is clear. As in the original.
      statusFlags.set( 0x40, wireFlag );
      bool unusedFlag;                     // never used: the original frame has an unreferenced byte here, above set()'s parameter

      if( bs->readFlag() )
         weaponArray->unpackWeaponLoadout( bs );

      // Read, handed to a setter, never tested. These ghost setters receive a null context,
      // unlike initSpawnedVehicle's calls.
      ecmRecord.setEcmEnabledState( bs->readFlag(), 0 );
      thermalRecord.setThermalEnabledState( bs->readFlag(), 0 );

      // The flag does not gate the call; it selects the argument, 1.0f or 0.0f.
      shieldRecord.recordClampToLimit( bs->readFlag() ? 1.0f : 0.0f );

      if( bs->readFlag() )
      {
         // The width is the Damage object's field doubled, taken from the object rather than the
         // wire, so it is only right if this client's Damage object holds what the server's does.
         esDamageRecord.unpackVariableWidthIndex( bs );
         latchedFlagByte = 1;
      }

      // A counted run: a gate flag, then one bit per weapon slot (the slot count is re-read each
      // pass), as the writer does with the same bound. The ghost section has no length prefix, so
      // a short read here would put every later field on the wrong bit.
      if( bs->readFlag() )
      {
         UInt8 *requestMask = &weaponArray->fireRequestMask;
         for( Int32 i = 0; i < weaponArray->mounts.size(); i++ )
            if( bs->readFlag() )
               *requestMask |= (UInt8) ( 1 << i );
      }
   }


   // The flag plus two style bits (the callee's type-word mask clears bits 27 and 28 only).
   // The first call is the enabled wire arm, with its two-bit style. The second call is not another
   // read: after a false wire flag, the code tests this object's current enable bit and calls
   // disable only when that bit is set.
   const bool highlightOn = bs->readFlag();
   if( highlightOn )
   {
      setObjectHighlightMarker( true, bs->readInt( 2 ) );
   }
   else if( getType() & SS_HIGHLIGHT_ENABLED )
      setObjectHighlightMarker( false, 0 );

   if( bs->readFlag() )
   {
      if( bs->readFlag() )
      {
         // The 5-bit field is a component id relative to the damage-region window; the absolute id
         // is the first region index plus this, and it is the argument explode is called with.
         destructionRegionId = bs->readInt( 5 ) + firstDamageRegion;
         destructionImpulse.x = bs->readSignedInt( SS_DESTRUCTION_IMPULSE_WIRE_BITS ) * SS_DESTRUCTION_IMPULSE_DECODE_SCALE;
         destructionImpulse.y = bs->readSignedInt( SS_DESTRUCTION_IMPULSE_WIRE_BITS ) * SS_DESTRUCTION_IMPULSE_DECODE_SCALE;
         destructionImpulse.z = bs->readSignedInt( SS_DESTRUCTION_IMPULSE_WIRE_BITS ) * SS_DESTRUCTION_IMPULSE_DECODE_SCALE;
         destructionImpulsePoint.x = bs->readSignedInt( SS_DESTRUCTION_POINT_WIRE_BITS ) * SS_DESTRUCTION_POINT_DECODE_SCALE;
         destructionImpulsePoint.y = bs->readSignedInt( SS_DESTRUCTION_POINT_WIRE_BITS ) * SS_DESTRUCTION_POINT_DECODE_SCALE;
         destructionImpulsePoint.z = bs->readSignedInt( SS_DESTRUCTION_POINT_WIRE_BITS ) * SS_DESTRUCTION_POINT_DECODE_SCALE;
         vehicleStateFlags.set( SS_VEHICLE_STATE_COMPONENT_GONE, bs->readFlag() );

         // The only gate on explode is the manager, reloaded here after the packet reads. The
         // other tests (component gone, live, locally owned, sound lookup) guard only the sound;
         // their failures join the explosion call.
         if( manager )
         {
            if( testVehicleStateFlag( SS_VEHICLE_STATE_COMPONENT_GONE )
                && isLiveVehicle() && isLocallyOwned() )
            {
               Sfx::Manager::Play( manager, SS_GHOST_COMPONENT_LOSS_SOUND_ID );
            }
            explode( destructionRegionId );
         }
      }
      else
      {
         // The else arm reads nothing. The same manager gate, so the two arms are "explode" and
         // "shed parts" under one stream bit; the writer sends this arm for a destroyed vehicle
         // whose killing region is negative.
         if( manager )
            breakIntoPartDebris();
      }
   }

   // Reached from both arms above and from the clear outer flag: the shield has just gone from
   // enabled to disabled with its strength byte still set, on a live vehicle.
   if( manager && !ssAlreadyDestroyed() && shieldWasEnabled
       && !shieldRecord.enabled && shieldRecord.strengthHigh )
   {
      Sfx::Manager::Play( manager, SS_GHOST_SHIELD_LOSS_SOUND_ID );
   }

   // A counted run, the last thing in the record: a count (4 bits), then per entry a 4-bit
   // sequence id and a flag giving the thread's direction (+1.0f or -1.0f); 4 + n*5 bits. The
   // writer sends the same shape from the animation-thread vector. A sequence the wire lists is
   // started and one the object runs that the wire no longer lists is stopped (the Vehicle members
   // of those names at the foot of this file).
   if( bs->readFlag() )
   {
      Int32 n = bs->readInt( 4 );
      Vector<int>   wireSequences( 5 );
      Vector<bool>  wireForward( 5 );
      Int32 i;
      for( i = 0; i < n; i++ )
      {
         wireSequences.push_back( bs->readInt( 4 ) );
         wireForward.push_back( bs->readFlag() );
      }

      for( i = 0; i < n; i++ )
         playSequenceAndReplicate( wireSequences[ i ], wireForward[ i ] );

      // A thread the object runs whose sequence the wire no longer lists is stopped; the list is
      // collected first because markGhostsDirty erases from the vector this walk reads.
      Vector<int>   unlisted( 5 );
      for( i = 0; i < animationThreads.size(); i++ )
      {
         Int32 k;
         for( k = 0; k < wireSequences.size(); k++ )
            if( animationThreads[ i ].seq == wireSequences[ k ] )
               break;
         if( k == wireSequences.size() )
            unlisted.push_back( animationThreads[ i ].seq );
      }
      for( i = 0; i < unlisted.size(); i++ )
         markGhostsDirty( unlisted[ i ] );
   }
}
