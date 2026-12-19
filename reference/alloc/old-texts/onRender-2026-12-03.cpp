// engine/SimGui/code/ssHudMtrRadar.cpp lines 1305-1501, as before the commit "2026-12-08 HudMtrRadar::onRender matches: Vehicle::getThrottle, turret arm as if/else, slope 0.93 - 0.87"; read by scripts/test_live.py (test_model_2026_12_03)
// heading, the translucent bitmap, and, with a working sensor, the rotating bezel, the caption (the sensor mode's tag and the range),
// the sweep needle, the contact markers, the bearing pips of the ordered and the tracked target (the tracked one coloured by the
// team of its object type) and, on the blink tick, a four-sample average of the vehicle's speed; then the speed text, the reactor
// level bar and the control axis' linear bar.
//@WRITTEN 0x00519b8c SimGui::HudMtrRadar::onRender
void HudMtrRadar::onRender( GFXSurface *surface, Point2I offset, const Box2I &updateRect )
{
   updateTeamColorIndex( surface );                                        // 0x00519ba3
   Point2I at( offset.x + gHudRadarGeometry[ m_canvasMeetsMinimumResolution ].frame.c8,
               offset.y + gHudRadarGeometry[ m_canvasMeetsMinimumResolution ].frame.c9 );   // 0x00519ba8..0x00519bfd
   Int32 mode = 0;                                                         // 0x00519bfb
   if( m_layoutSettings[ 0 ] == 2 )                                        // 0x00519c03
      mode = 1;                                                            // 0x00519c0e
   if( m_layoutSettings[ 0 ] == 4 )                                        // 0x00519c15
      mode = 2;                                                            // 0x00519c20
   GFXBitmap *bitmap = m_bitmaps[ m_canvasMeetsMinimumResolution ]->getBitmap( mode );   // 0x00519c27..0x00519c6d
   if( phaseTick() )                                                       // 0x00519c70  slot +0x13c
   {
      if( m_phaseMode == 1 )                                               // 0x00519c7e
         drawHighlightOnPhase( surface, at );                              // 0x00519c9b
      else
         drawHighlightOffPhase( surface, at );                             // 0x00519cb9
      return;
   }
   Parent::onRender( surface, offset, updateRect );                        // 0x00519cc3..0x00519cda  0x00516118
   if( !m_isShown || !m_watchedVehicle )                                   // 0x00519cdf..0x00519cf5
      return;
   refreshHud();                                                           // 0x00519cff  slot +0x138
   float heading = ssAiComputeHeadingFromVector( &m_watchedVehicle->transform );   // 0x00519d05..0x00519d15
   if( heading < 0.0f )                                                    // 0x00519d18
      heading += HUD_RADAR_HEADING_TURN;                                   // 0x00519d26
   float cosine = cos( heading );                                          // 0x00519d3b
   float sine = sin( heading );                                            // 0x00519d4f
   surface->setAlphaSource( GFX_ALPHA_CONSTANT );                          // 0x00519d57..0x00519d64
   surface->setConstantAlpha( HUD_RADAR_BITMAP_ALPHA );                    // 0x00519d67..0x00519d71
   surface->drawBitmap2d( bitmap, &at, GFX_FLIP_NONE );                    // 0x00519d74..0x00519d87
   surface->setAlphaSource( GFX_ALPHA_NONE );                              // 0x00519d8a
   surface->setHazeSource( GFX_HAZE_NONE );                                // 0x00519d94
   surface->setShadeSource( GFX_SHADE_NONE );                              // 0x00519da1
   surface->setAlphaSource( GFX_ALPHA_NONE );                              // 0x00519dae
   surface->setFillMode( GFX_FILL_CONSTANT );                              // 0x00519db8
   if( m_watchedVehicle->sensorRecord.boundComponentId() && !m_watchedVehicle->sensorRecord.isDisabled() )   // 0x00519dcd..0x00519e0a
   {
      drawRotatedHudGauge( surface, at, heading );                         // 0x00519e10..0x00519e27
      char caption[ 200 ];
      const char *label = SimTagDictionary::getString( manager, m_watchedVehicle->sensorRecord.getMode() == 0 ? IDSTR_RADAR_ACTIVE : IDSTR_RADAR_PASSIVE );   // 0x00519e2c..0x00519e54
      sprintf( caption, HUD_RADAR_CAPTION_FORMAT, label, (double) m_range );   // 0x00519e57..0x00519e78
      Point2I captionAt = gHudRadarGeometry[ m_canvasMeetsMinimumResolution ].frame.captionAnchor;   // 0x00519e7b..0x00519ea3
      captionAt.x += at.x;                                                 // 0x00519ea6
      captionAt.y += at.y;                                                 // 0x00519eac
      captionAt.x -= m_resourceSets[ m_canvasMeetsMinimumResolution ].font->getStrWidth( caption ) >> 1;   // 0x00519eb2..0x00519ed2
      surface->drawText_p( m_resourceSets[ m_canvasMeetsMinimumResolution ].font, &captionAt, caption );   // 0x00519ed5..0x00519f0c
      updateRotatedBitmapCorners( m_watchedVehicle->updateScopeRangeExtents(), m_watchedVehicle->getHeading() );   // 0x00519f0f..0x00519f36
      drawThreeSegmentIndicator( surface, at );                            // 0x00519f3b
      renderCenteredBitmap( surface, at );                                 // 0x00519f54
      drawTargetHudOverlay( surface, at, cosine, sine );                   // 0x00519f6d
      ESNavMarker *order = ssRefreshOrderTargetEntry( m_watchedVehicle );  // 0x00519f8c
      if( order )                                                          // 0x00519f97
      {
         Point3F offsetToOrder = order->getTransform().p;                       // 0x00519f9f..0x00519fb8
         offsetToOrder -= m_watchedVehicle->transform.p;                   // 0x00519fbe..0x00519ff0
         float bearing = ( offsetToOrder.x == 0.0f && offsetToOrder.y == 0.0f ) ? 0.0f
                         : m_atan( offsetToOrder.x, offsetToOrder.y );   // 0x00519ff5..0x0051a04b
         bearing = HUD_RADAR_QUARTER_TURN - bearing + heading;             // 0x0051a04e..0x0051a062
         drawRotatedHudGauge2( surface, HUD_RADAR_ORDER_PIP_COLOR, at, bearing );   // 0x0051a065..0x0051a079
      }
      SimObject *target = m_watchedVehicle->trackedTarget;                 // 0x0051a07e..0x0051a084
      if( target )                                                         // 0x0051a08a
      {
         Point2F toTarget = static_cast<SimCollideable *>( target )->getTransform().p;   // 0x0051a092..0x0051a0a0
         toTarget -= m_watchedVehicle->transform.p;                        // 0x0051a0a3..0x0051a0be
         float distance = m_hyp( toTarget.x, toTarget.y );                 // 0x0051a0bf..0x0051a0e5
         float azimuth = ( toTarget.x < distance ) ? m_acos( toTarget.x / distance ) : 0.0f;   // 0x0051a0e8..0x0051a115
         if( toTarget.y < 0.0f )                                           // 0x0051a118..0x0051a124
            azimuth = HUD_RADAR_FULL_TURN_RADIANS - azimuth;               // 0x0051a126
         azimuth -= HUD_RADAR_TRACK_OFFSET;                       // 0x0051a132..0x0051a13e
         Int32 team;                                                       // the target's team by its kind, 0x0051a141..0x0051a1dd
         switch( target->getType() & HUD_CONTACT_TYPE_MASK )
         {
            case HUD_CONTACT_TYPE_VEHICLE_B:
            case HUD_CONTACT_TYPE_VEHICLE_C:
            case HUD_CONTACT_TYPE_VEHICLE_D:
            case HUD_CONTACT_TYPE_VEHICLE_A:
               team = static_cast<Vehicle *>( target )->team;
               break;
            case HUD_CONTACT_TYPE_SHAPE:
               team = static_cast<StaticShape *>( target )->teamMask;
               break;
            case HUD_CONTACT_TYPE_INTERIOR:
               team = static_cast<StaticInterior *>( target )->team;
               break;
            default:
            {
               SSTargetQuery494Reply query;
               query.type = HUD_CONTACT_TARGET_QUERY;
               query.teamMask = 0;
               query.definitionBase = 0;
               query.displayText = 0;
               target->processQuery( &query );
               team = query.teamMask;
            }
         }
         Int32 teamColor;
         switch( team )                                                    // 0x0051a1dd..0x0051a1e2
         {
            case 1:  teamColor = HUD_TEAM_COLOR_FIRST;     break;          // 0x0051a20d
            case 2:  teamColor = HUD_TEAM_COLOR_FIRST + 1; break;          // 0x0051a216
            case 4:  teamColor = HUD_TEAM_COLOR_FIRST + 2; break;          // 0x0051a21f
            case 8:  teamColor = HUD_TEAM_COLOR_FIRST + 3; break;          // 0x0051a228
            case 0:  teamColor = HUD_TEAM_COLOR_NEUTRAL;   break;          // 0x0051a231
         }
         Int32 color;
         if( g_ssTeamsEnabled )                                            // 0x0051a238
            color = ( target->getType() & HUD_BLIP_TYPE_TEAMED ) ? teamColor : HUD_TEAM_COLOR_NEUTRAL;   // 0x0051a242..0x0051a265
         else if( target->getType() & HUD_BLIP_TYPE_VEHICLE_LIKE )         // 0x0051a267..0x0051a287
            color = HUD_RADAR_VEHICLE_PIP_COLOR;                           // 0x0051a289
         else
            color = ( target->getType() & HUD_BLIP_TYPE_TURRET ) ? teamColor : HUD_TEAM_COLOR_NEUTRAL;   // 0x0051a290..0x0051a2ba
         renderRotatedIndicator( surface, color, at, heading - azimuth );  // 0x0051a2bf..0x0051a2e1
      }
   }
   if( blinkTick() )                                                       // 0x0051a2e6  slot +0x134
   {
      float speed = m_watchedVehicle->getSpeedScale() * ( m_watchedVehicle->forwardSpeed * HUD_RADAR_METERS_PER_SECOND_TO_KPH );
      m_speedReadout.samples[ m_speedReadout.sampleCount++ % HUD_RADAR_SPEED_SAMPLES ] = speed;   // 0x0051a35b..0x0051a37a
      sprintf( m_speedReadout.text, HUD_RADAR_SPEED_FORMAT,
               (double) ( ( m_speedReadout.samples[ 0 ] + m_speedReadout.samples[ 1 ] + m_speedReadout.samples[ 2 ] + m_speedReadout.samples[ 3 ] )
                          / ( m_speedReadout.sampleCount > HUD_RADAR_SPEED_SAMPLES ? HUD_RADAR_SPEED_SAMPLES : m_speedReadout.sampleCount ) ) );   // 0x0051a381..0x0051a3d6
   }
   Point2I speedAt = gHudRadarGeometry[ m_canvasMeetsMinimumResolution ].frame.speedAnchor;   // 0x0051a3d9..0x0051a404
   speedAt.x += at.x;                                                      // 0x0051a40d
   speedAt.y += at.y;                                                      // 0x0051a416
   speedAt.x -= m_resourceSets[ m_canvasMeetsMinimumResolution ].font->getStrWidth( m_speedReadout.text ) >> 1;   // 0x0051a41c..0x0051a43c
   surface->drawText_p( m_resourceSets[ m_canvasMeetsMinimumResolution ].font, &speedAt, m_speedReadout.text );   // 0x0051a442..0x0051a48e
   surface->setFillMode( GFX_FILL_CONSTANT );                              // 0x0051a491
   float reactorLevel = m_watchedVehicle->reactorState.scaledComponentHits();   // 0x0051a49b..0x0051a4be
   renderPercentBar( surface, at, ssSubsystemLevelFraction( &m_watchedVehicle->reactorState ) * reactorLevel );   // 0x0051a4c4..0x0051a4f4
   surface->setFillMode( GFX_FILL_CONSTANT );                              // 0x0051a4f9
   // OPEN: 706/734 (layout 727): only this call is left.  The original loads m_watchedVehicle once (eax) and
   // multiplies throttleScale by the axis; an inline (static or Vehicle member) does that but adds a frame slot near
   // the top and shifts the whole frame (471).  Tried: operand order, a pointer local, both helpers as members.
   // Also (Opus review): Vehicle::getThrottle(), static inlines by pointer / reference / (scale, axis) -- every
   // pointer-taking inline grows the frame by 4; with it, reactorLevel or the speed local folded away: worse.
   // OPEN (pass 2, opus): unchanged.  Tried: `m_watchedVehicle->throttleScale * m_watchedVehicle->controlAxes[ 1 ]->current` (726),
   // a `float throttle` local in both operand orders (722), `( *m_watchedVehicle ).controlAxes` (726).
   // OPEN (pass 3, opus): `Vehicle *vehicle = m_watchedVehicle;` (pointer, reference, block-scoped): 672 layout, spilled (90
   // table entries); `ssm alloc --solve` on it: "vehicle must not be a register candidate" 681 / 734 at best, so the original's
   // single load is a temporary (an inline's `this`), not a named local.
   // OPEN (pass 4, opus): `alloc --scratch` #245 ("one request fewer since `mov eax,esi`") is this statement: the original
   // makes one load of m_watchedVehicle where ours makes two (the joined chain).  Not retried: the forms above stand.
   // OPEN (pass 5, opus): 706/734 (727), unchanged.  The original's order is throttleScale (+0x4fc) then the axis, one load
   // in EAX (`mov eax,[ebx+0x1ec]; mov edx,esi; fld [eax+0x4fc]; mov eax,[eax+0x5b4]; fmul [eax+0x44]`).  Tried (--combine):
   // a file-static `ssRadarThrottle( Vehicle *v )` returning `v->throttleScale * v->controlAxes[ 1 ]->current` (471/676,
   // the frame changes from the top), the same by `const Vehicle &`, with reactorLevel folded into the call (482/659;
   // folded alone 685/712).  The shapes kinds were not run here (budget).
   // OPEN (pass 6, opus): size: this statement is the module's whole difference (+8: the second m_watchedVehicle load, 6
   // bytes, and the pool's alignment).  The 32-byte "unclaimed" 0x0051a564 is this function's own constant pool (a long
   // double at 0x0051a560), and the nine 8-byte ones at 0x0051b52c.. are the adjustor thunks of the class's vtable (ours:
   // `3$vsn`, 72 bytes, the same).  The table has 90 entries, ties at 2 around the cut.  Tried with the shipped operand
   // order: `bearing` folded into the call (2536 B, 694 layout), reactorLevel folded (2552 B, 712): neither.
   // OPEN (pass 7, opus): 706/734 (727).  `alloc --table`: the cut falls inside a tie at priority 2 (#30 c5 the last in,
   // #31 c6 the first out; c6..c65 are all 2), so an inline's `this` temporary made at this statement (late in the list)
   // at weight 2 is always cut and homed (the frame +4 earlier passes saw).  In the original it is in EAX: it weighs more
   // than 2, or the tie group above it is one entry shorter.  No form compiled this pass.
   // OPEN (pass 8, opus): PROVEN: `static inline float hudThrottle( Vehicle *v ) { return v->throttleScale *
   // v->controlAxes[ 1 ]->current; }` called here puts the inline's `this` (3) above the cut, which pushes line 1310's
   // <temp> (c5) out (the 471 frame shift); `--rewrite` on that variant dropping ANY ONE memory-only entry above the cut
   // (-c28 bearing, -c45 teamColor, -c12 heading, -c39 azimuth, -c35 distance, -c7 mode, -c11 ndx, -c36) gives 732/734,
   // every instruction of the function (only the constant pool after `ret` differs).  So the original has this inline (or
   // the like: one load of m_watchedVehicle as a temporary) AND one entry fewer of weight >= 2.02 above the cut: the
   // nearest are bearing (4 mentions x 0.5) and teamColor (2.34).  Not found: bearing folded into the call (721/722, but
   // the original stores bearing to its home before the push), bearing as one statement (723), an if form (671); `at`
   // built by set(), by `= offset` and +=, by two stores, with and without the inline (664-683).
   // OPEN (pass 9, opus): 706/734 (727).  With hudThrottle the cut is `#30 team (2.02) | #31 c5 (2.00)`; the original needs
   // one entry above 2.02 fewer whose home stays (a memory-only float or the like going under 2.00, not vanishing: a
   // merged or folded local also removes its home and moves the frame).  bearing (4 x 0.505 = 2.02) is the nearest: one of
   // its mentions one `if` deeper would do, with the same code.  No accessor exists: throttleScale is read only here and
   // in ssVehicleModule.cpp as `ssAxisSample( co->controlAxes[ 1 ] ) * co->throttleScale`; this file already defines
   // `Vehicle::getSpeedScale()` inline, the natural home for a `Vehicle::getThrottle()`.  Tried with the inline: `--shapes
   // all,rereadunsafe,cacheunsafe` and `--climb --beam 2 --budget 300` (best 723/725: `Point2F toTarget; toTarget = ..;`
   // plus a ternary as if/else, a locator; the declared-then-assigned Point2F/Point3F/Point2I locals alone 712-720),
   // `toTarget.len()` (same code and table), azimuth's `-=` as `= azimuth -`, `heading - azimuth` stored back into azimuth,
   // color as if/else with a neutral initialiser (667-724).
   // OPEN (pass 10, opus): 706/734 (727).  The sums by the fold rule, from `alloc --table` with hudThrottle: the sensor if
   // and the target if do NOT fold (the switches' end labels), the order if does.  bearing = 4 x 129 units (def ?:, the
   // reassignment's read and def, the push: all in the folded order if) = 516 = 2.02; teamColor = 5 switch-arm defs x 43
   // (256/6 + 1: five cases, no default) + the then-arm ?: read 129 + the last else's ?: read 256 = 600 = 2.34; team = 4
   // arm defs x 65 + the switch read 256 = 2.02 (EAX in the original: must stay); distance 3 x 256; azimuth 3 x 256 + 2 x
   // 129; mode 256 + 2 x 129 + 256.  No rewrite with the same code moves one of them under 512: bearing's four mentions
   // are all stored or pushed in the original (`fstp [ebp-0x44]` at the ?: join, again after the reassignment, `push`);
   // teamColor's last read needs a folded then-arm, which puts the turret arm before the vehicle-like arm in the code;
   // folding the target if halves a dozen entries at once.  `ssm live`'s chain has the target if folded (distance 1.51,
   // teamColor 4.03) where the table has it whole (3.00, 2.34).  Not tried: `Vehicle::getThrottle()` in the header (the
   // static inline is the same temporary).
   drawLinearGaugeBar( surface, at, m_watchedVehicle->controlAxes[ 1 ]->current * m_watchedVehicle->throttleScale );

}
