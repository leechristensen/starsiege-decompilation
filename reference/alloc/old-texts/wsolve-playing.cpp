// game/code/ssShapeObject.cpp lines 897-1037, as before the commit "2026-12-02 playingAnimationsChanged matches: playing flag declared before the loop, else arm"; read by scripts/test_alloc.py (section_wsolve_known)
// `(void) x` probes on this/changed/i/bit (13): nothing moves `changed` out of bl.
// OPEN (pass 2, opus): 27/48 (32 layout); tried: --probe (`(void) part;` 32/34 but spills `changed` to [esp]); grid of
// `m_parts[ i ].m_animationTime = ...` without the reference x `for( int i` x `const UInt8` / `int changed` (best 29/34 with
// `int changed`, frame and `changed` still wrong); plain `( changed & ( 1 << i ) )` / `!= 0` tests in place of
// ssAnimBitSet(..) == true (worse, 21-24).
// OPEN (pass 3, fable): unchanged, 27/48.  The original moves this to esi at entry and keeps `changed` in al across the whole loop
// (`mov edi,eax; and edi,0xff` per test), i.e. this outranks changed and changed takes the freed eax.  Tried: no `changed` at all
// (`getPlayingAnimations() ^ oldPlaying` in the test and in the loop: 13, 140 bytes, recomputed each time), `UInt8 changed; if(
// ( changed = .. ) == 0 ) return;` (27), the body inside `if( changed ) { .. }` (27).  Untested: the loop as an inline member
// taking the changed mask by value.
// OPEN (pass 4, fable): unchanged, 27/48, 127 against 131 bytes.  `ssm live`: EAX this to the end, EBX changed, EDX i, ECX part;
// the shared `1 << i` (ESI) is not listed.  The original: EDX i, ECX part, EBX the shift, ESI this, EAX changed.  The four
// bytes are `mov esi,eax` / `mov eax,esi`: this leaves EAX although nothing but the last call needs it.  By the model that is
// the shift placed BEFORE changed (taking EBX), changed then needing a byte register with only AL left, and this evicted to the
// next free one (ESI).  A bare `this;` after setMaskBits gives 131 bytes but another allocation (this EBX first, changed DL by
// `xor dl,al`, i EAX, shift ESI: 27 layout), so a life across the call is not it; `this;` in the return arm or at the loop's
// top: no change.  Lowering changed or raising the shift did not reorder them: the first test as `( ( changed & ( 1 << i ) )
// != 0 ) == true`, operands swapped, `bool( changed & ( 1 << i ) ) == true`, the helper's arguments swapped, the same four for
// the second test (14 combinations: all the code as now, so an inline's argument copy did not weigh here); `int bit = 1 << i;`
// / `UInt32 bit` in the loop with either test form (123 / 119 bytes: bit takes ESI and the copies go), each with and without
// the part reference and `for( int i`.  The model's order (i, changed, shift) holds for ours; what puts the shift first in the
// original is not found.  Also no change: `UInt8 changed = getPlayingAnimations(); changed ^= oldPlaying;`, `= changed ^
// oldPlaying`, `= oldPlaying; changed ^= getPlayingAnimations();`, one or two bare `changed;` after the definition, each with
// `if( changed == 0 )` and `for( int i`.  (simTSShape.cpp, the same author: `if( x == true )`, `bool( x ) == true`, `int bit = 1 << index;`.)
// OPEN (pass 6, opus): 27/48 (32 layout).  Written again from the bytes, it is this body (changed = playing ^ old, one shared
// `1 << i` temporary, two `bool(..) == true` tests, playing re-read in the loop, the count re-read each test).  `ssm alloc
// --against --solve`: MATCH when `this` (priority 15.01) ranks below the shift temporary @temp2 (8): the original's `this`
// weighs about half ours, i.e. its loop does not count `this` per member access the way ours does (getters, m_parts[ i ],
// manager): look for a form whose loop reaches the members through something other than `this` mentions (an inline taking
// the shape, a pointer the loop does not name).  --shapes --climb: only `changed = old; changed ^= ..` (dist 28 -> 26, same score).
// OPEN (pass 5, opus): unchanged, 27/48.  `ssm live --against`: `ESI = this [ours EAX], EAX = changed [ours EBX]`; the shift
// is a statement value (`inside: ESI [original EBX]`), not a ranked candidate, so the original's EBX is free of any global
// candidate: its global set is i EDX, part ECX, this ESI, changed AL, and the statement values take EBX then EDI.  So the
// question is only why `this` leaves EAX: the model's one rule for that (a life across a call) gives `this` EBX (`this;`
// after setMaskBits).  Locators: `(void) part;` (part 3 loop mentions) puts the shift in EBX as shipped but `changed` in a
// slot (32/48); with `{ this; return; }` in the early return, `this;` after setMaskBits, or `changed;` before the test, in a
// --combine grid: nothing better.  Tried also `if( changed ) { loop; setMaskBits(); }` (the same registers), `Int32 i` /
// `int i`, `UInt8` / `const UInt8` / `UInt32` / `int changed` with `!changed`, `changed == 0`, `changed == false`: 28/48 with `UInt32
// changed` (123 bytes), 29/48 with `int changed` (125 bytes): neither keeps the original's byte register.  m_playingAnimations / m_currNumAnimations
// are private to SimTSShape, so the getters stand.
// OPEN (pass 7, opus): 37/48 (41 layout), from 27, with the two tests as named UInt8 locals (wasChanged, then playing inside its
// arm; the form of the matched loop at 0x00455170).  this ESI and changed AL now as shipped; left: the shift sits in EDI and the
// zero-extended `changed` in EBX, the reverse.  `alloc --solve`: MATCH when playing (4.01: def + use in the arm) outranks wasChanged
// (8: def + use at loop level), 3.99 short.  Tried: `if( wasChanged == false ) continue;` / both tests as `!= true` continues (32),
// `playing = wasChanged == true && ..` (27), bool / non-const types and bare `if( x )` tests (35-37), `int bit = 1 << i` (23),
// `? true : false` (35), no reference for part (37); --shapes --climb: nothing; the matched loop's spellings (`== 1`, `i++`, the
// part reference first in the body): 37 or worse.
// OPEN (pass 8, opus): colouring (model right in all 8): @temp5 (the shared `1 << i`, con 0x10c4: ECX refused, demand 2, byte
// demand 1) conflicts with i EDX, this ESI, wasChanged ECX, changed EAX; at its turn the only free byte register is EBX, so the
// byte rule leaves it ESI/EDI/EBP: EDI, and the zero-extended `changed` takes EBX.  The original's EBX needs temp5 coloured
// while a second byte register is free: wasChanged out of the top three (below temp5), or not conflicting with temp5.
// Tried: wasChanged inline in the test as `( .. != 0 ) == true` / `bool( .. ) == true` (32), `!= 0` (28); one shared `UInt8 set`
// for both flags (the same code as now, 41); `( wasChanged = .. ) == true` (32).
// OPEN (pass 9, opus): 37/48 (41), 127 bytes against 131.  --flow: same computation; the bytes: the shared `1 << i` in EBX,
// a copy in ECX ANDed with `changed` zero-extended into EDI (`mov edi,eax; and edi,0xff`, the 4 bytes ours lacks: ours
// `xor ebx,ebx; mov bl,al`).  Tried: `bool wasChanged = ..; if( wasChanged == true && ( ( ( 1 << i ) & getPlayingAnimations() )
// != 0 ) == true )` 37/42 at 132 bytes but the shift is no longer shared (recomputed for the second test): not kept; its
// spellings (UInt8/const bool, `!= false`, operands swapped) 36-37; both tests in one `&&` with no locals, `bool(..) == true`
// or `!= 0 ) == true` (27/32); both locals before one `&&` (32/36); one `UInt8 isSet` reassigned (27/32).
//@WRITTEN 0x004525b0 StaticShape::playingAnimationsChanged
void StaticShape::playingAnimationsChanged( const UInt8 oldPlaying )
{
   UInt8 changed = getPlayingAnimations() ^ oldPlaying;           // 0x004525b5..0x004525bb
   if( !changed )                                                // 0x004525bd
      return;

   for( Int32 i = 0; i < getCurrNumAnimations(); ++i )
   {
      const UInt8 wasChanged = ( ( 1 << i ) & changed ) != 0;
      if( wasChanged == true )
      {
         const UInt8 playing = ( ( 1 << i ) & getPlayingAnimations() ) != 0;
         if( playing == true )
         {
            Part &part = m_parts[ i ];
            part.m_animationTime = manager->getCurrentTime();
         }
      }
   }
   setMaskBits( NetMaskPartFlags );                                          // 0x00452623..0x0045262a
}


//=================================================================================================
// THE SIX CALLERS
//=================================================================================================
//
// All six shipped call sites now use StaticShape::runStructureScript: onAdd, onEnabled,
// onDisabled, onDestroyed, onAttacked and onScan. The member keeps the server test, virtual
// refresh-before-slot-read order, sixteen-pointer argv buffer, and unchanged argc passed to execute.


//@ 0x00452634
void StaticShape::refreshCollisionLevel()
{
   // The state byte is compared with true, so any other value is BBox.  A destroyed shape
   // collides by its hulk's setting.
   const bool destroyed = getIsDestroyed();
   if( !destroyed )
      collisionImage.collisionLevel = m_state604 == true ? SimCollisionTS3Image::CollideFaces
                                                         : SimCollisionTS3Image::CollideBBox;
   else
      collisionImage.collisionLevel = m_state605 == true ? SimCollisionTS3Image::CollideFaces
                                                         : SimCollisionTS3Image::CollideBBox;
}

//@WRITTEN 0x00452678 StaticShape::processEvent
bool StaticShape::processEvent( const SimEvent *ev )
{
   switch( ev->type )
   {
      case SimEditEventType:                                      // shipped 0x419, 0x004550a4
         return onSimEditEvent( static_cast<const SimEditEvent *>( ev ) );

      case SimDamageEventType:                                    // shipped 0x433, 0x00452890
         // const_cast because the handler MUTATES the event: the friendly-fire arm scales
         // ev->damageValue in place, which is what the shipped code does through a non-const
         // pointer.  The engine's own signature is what forces the cast here, not a choice about
         // ownership.
         return handleDamageEvent( const_cast<SimDamageEvent *>(
                                      static_cast<const SimDamageEvent *>( ev ) ) );

      case SS_EV_TRIGGER_VOLUME:                                  // shipped 0x452, 0x004526d4
         return updateTrackedObjects( static_cast<const TargeteurChangedEvent *>( ev ) );

      case SimTriggerEventType:                                   // shipped 0x420, 0x004529e4
         return onSimTriggerEvent( static_cast<const SimTriggerEvent *>( ev ) );

      case SimMessageEventType:                                   // shipped 0x401, 0x004527b8
         return onSimMessageEvent( static_cast<const SimMessageEvent *>( ev ) );

      case SS_EV_RUN_TRIGGER:                                     // shipped 0x469, 0x00452844
         return runScanScript( static_cast<const ScanEvent *>( ev ) );

      default:                                                    // 0x00691738
         return Parent::processEvent( ev );
   }
}

//
// ssShapeEvents.cpp -- native StaticShape event members for the recovered event arms.
