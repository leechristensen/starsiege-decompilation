// game/code/ssDamageCtor.cpp lines 765-974, as before the commit "2026-12-03 Damage::repair matches: self arm first, else-if after the fill, locals in place"; read by scripts/test_alloc.py (section_wsolve_known)
         {
            const float v = link->cur;                                 // 0x00463e96
            link->curBits = 0;                                         // 0x00463e9e
            apply( link->containee, ctx, v, type, 1 );                 // 0x00463eb4
            taken -= v;                                                // 0x00463eba, fld v ; fsubr
         }
      }
   }
}

// OPEN: 135/190 layout. The original keeps `remaining` (ecx) in esi and the entry in ebx; the push_back temporary goes through a frame slot and the restoredVec address in edi. Ours spills `remaining` to [ebp-4] and gives esi to the vec address and edi to the temporary. Tried: push_back( entry ) / without this-> (worse), --probe (no hit), `entry + 0` kept as in destroyEntry.
// OPEN (pass 3, opus): 117/190 (layout 140), unchanged.  Sweep d's chain (`lgap = entry->attached[ slot - 1 ]->max - link->cur`,
// `link->cur = *remaining + entry->attached[ slot - 1 ]->cur`, layout 172) refused: no call lies between the reads, so the meaning
// holds, but the original loads the element once (edx) and reads max and cur through it; the chain's gain is remaining moving to esi
// from re-reads the original does not have.  Also tried: lgap computed from two `entry->attached[ slot - 1 ]` reads before `link`
// is declared (184 layout, 161 exact, same false re-reads), no `link` local at all (123).  ssm live: remaining (weight 19) gets a slot
// while the push_back temporary copy of entry and &restoredVec take edi/esi; the original keeps that temporary in [ebp-8].
// OPEN (pass 2, opus): 140/190 layout (was 135): applied the link arm as the `else` of `if( slot == 0 ) {..; break; }`
// (the original's two jmps), `entry->repairCursor++ % ( size + 1 )` with no cursor local, `if( !entry->armor ) return;`
// before `armor = entry->armor`, `*remaining -= gap`, `*remaining = 0.0f`.  Every instruction now agrees except where
// `remaining` lives: ours keeps it in slot [ebp-8] (ssm live: no register at all, even with EDI unused when push_back
// takes plain `entry`), the original in ESI with the push_back temporary in [ebp-8].  Tried with those: push_back( entry )
// (-3), a `Damage::Component *e = entry;` copy (0), `entry->curHits += *remaining` (0), `for( ; *remaining > 0.0f; )` (0).
// OPEN (pass 4, opus): 117/190 (140 layout).  Written again from the bytes it is this body (this in [ebp-4], entry EBX,
// remaining ESI, the push_back temporary in [ebp-8], gap/lgap/agap in [ebp-0xc/-0x10/-0x14], the loop test at the bottom, the
// self arm's `break` after the linked repair, the link arm falling back to the test).  `ssm alloc --against --solve`: MATCH
// when `link` (30.01, the compiler's count; the text model says 15) ranks below `remaining` (25.04): ours counts link about
// 5 too heavy.  Tried, all the same code: `+=` for link->cur, armor->cur and entry->curHits (--combine); the copy arm as an
// explicit `else` (same) or first with the fill arm in the else (136); --shapes --climb: lgap inlined into the test (155 layout
// but dist 194 -> 275 and the original has lgap in a slot: not kept).
// OPEN (pass 5, opus): 117/190 (140 layout), unchanged.  The compiler's 30.01 for `link` is the text with the link arm NOT halved
// (def, max, cur, maxBits, curBits, containee at the loop's 4 = 24, the fill arm's cur, cur, containee at 2 = 6): an `else` after
// a `break`/`return` arm counts as straight-line code, so the text model's 15 is wrong, not the compiler.  Needed: link -5 (1.25
// loop-level mentions) or remaining +5.  Tried: the copy arm as an explicit `else { .. }` / `else link->curBits = ..;` with one
// call after it / `link->cur = link->max` (all the same code, 117); `if( *remaining > lgap ) { copy } else { fill; return; }`
// (113); one call after an if/else and `if( !( *remaining > 0.0f ) ) return;` (130/177 layout but 496 bytes, one call where the
// original has two: not it); --solve --source (expandpartial, cacheunsafe, compound: none rises); --probe: `(void) &link;` 178 layout.
// Confirmed afterwards: `else if( slot > 0 )` (or `if( slot != 0 )` after the self block) gives every register as shipped,
// 172/190 and 190 layout, but adds `test eax,eax; jle` (508 bytes against 504): the link arm must be a conditional arm the
// counting halves, with no test of its own.  Not found which shape does that; `if( !slot )` and no `else` (532 bytes): no.
// OPEN (pass 6, opus): 117/190 (140 layout), unchanged.  `alloc --scratch` #20 (`*remaining = 0.0f`'s xor EAX against
// EDX) is "not explained by the round": it follows from `remaining` living in a slot (pass 4/5's colouring), not from a
// temporary.  A `switch( slot )` cannot carry the self arm's loop `break`.  readlocal/chainsplit/predlocal/asgncond/callargs/
// reversecond/elsereturn --climb: nothing.
// OPEN (pass 7, opus): not a class-typed `link` or `remaining`: the original's frame is this [ebp-4], the push_back temporary
// [ebp-8], gap, lgap, agap (0x14 bytes) with no home for link (a register) and remaining in ESI, so neither is a memory
// variable there; an aggregate would give it a home.  Left: pass 5's weight question (link about 5 too heavy).
// OPEN (pass 8, opus): size 500 against 504 (was 536).  The link arm first, `if( slot != 0 ) { link } else { self; break; }`,
// halves link's loop mentions: remaining takes ESI and every instruction is the original's (115/190, 155 layout); what is
// left is block order: the original has the self arm first with a dead `jmp` after its `break` (2 bytes) and the link arm
// falling into the loop test (ours ends it with a `jmp`).  The shape that keeps the self arm first and still halves link is
// not found.
// OPEN (pass 9, opus): colouring (model right in all 16): entry EBX, remaining ESI, this none (demand 3, con 1fc7), slot EAX, armor EDX as the original; the colouring is now the original's, so what is left is pass 8's block order, not a register.
// OPEN (pass 10, opus): 120/190 (155), 500 bytes against 504: the locals C-style at the top (`slot, link, lgap, gap, armor,
// agap`; the sweep's bodydecl 117, armor/agap added 120).  Still pass 8's block order.  The self arm first as `if( slot == 0 )
// { self; break; } else { link }` (the original's order and dead jmp) is 536 bytes, 117/140, and `--solve` on it: MATCH when
// "link must rank below remaining: it is 4.98 too heavy" (entry 31.81, link 30.01, remaining 25.04).  Tried on that form:
// `*remaining = *remaining - gap;` (no change), the link arm's copy path in the `if` and the fill in the `else` (113), an
// explicit `else` around the copy path (same).  Untried: a natural form that takes two full-loop mentions off `link`.
//@WRITTEN 0x00463ee8 Damage::repair
void Damage::repair( Damage::Component *entry, float *remaining, UInt8 filter )
{
   Int32 slot;
   Damage::Configuration *link;
   float lgap;
   float gap;
   Damage::Configuration *armor;
   float agap;
   if( filter != 0 && entry->tag == IDMNT_NANO_L )                   // 0x00463efb / 0x00463f02
      return;

   if( entry->queued != 0 )                                        // 0x00463f11
   {
      entry->queued = 0;                                           // 0x00463f19
      this->restoredVec.push_back( entry + 0 );   // 0x00463f26..42  a temporary, as in destroyEntry
   }

   while( *remaining > 0.0f )                                          // 0x00464057, ja
   {
      slot = entry->repairCursor++ % ( entry->attached.size() + 1 );

      if( slot != 0 )
      {
         link = entry->attached[ slot - 1 ];
         lgap = link->max - link->cur;
         if( !( *remaining > lgap ) )
         {
            link->cur = *remaining + link->cur;
            repair( link->containee, remaining, filter );
            return;
         }
         link->curBits = link->maxBits;
         repair( link->containee, remaining, filter );
      }
      else
      {
         gap = entry->maxHits - entry->curHits;
         if( !( *remaining > gap ) )                                   // 0x00463f75, ja -> fill
         {
            entry->curHits = *remaining + entry->curHits;        // 0x00463f7e
            *remaining = 0.0f;                                  // 0x00463f81, xor edx
            this->anyChanged = 1;                                    // 0x00463f86
            if( !entry->changed )                        // 0x00463f8a..0x00463f9b
            {
               changedCount++;
               entry->changed = 1;
            }
            return;
         }

         if( !( gap == 0.0f ) )                                        // 0x00463fb0, je
         {
            *remaining -= gap;                             // 0x00463fb5, fsubr
            entry->curHitsBits = entry->maxHitsBits;                     // 0x00463fbc, a dword copy
            this->anyChanged = 1;                                    // 0x00463fc2
            if( !entry->changed )                        // 0x00463fc6..0x00463fd3
            {
               changedCount++;
               entry->changed = 1;
            }
         }

         if( entry->linkedIndex != -1 )                                 // 0x00463fda
            repair( this->entryVec[ entry->linkedIndex ],
                                remaining, filter );                   // 0x00463ffd, slot +0x0c
         break;
      }
   }

   if( !entry->armor )
      return;
   armor = entry->armor;

   agap = armor->max - armor->cur;           // 0x00464071
   if( !( agap == 0.0f ) )                                             // 0x00464086, je
      if( !entry->changed )                              // 0x00464088..0x00464095
      {
         changedCount++;
         entry->changed = 1;
      }

   if( !( *remaining > agap ) )                                        // 0x004640a1
   {
      armor->cur = *remaining + armor->cur;              // 0x004640a8
      repair( armor->containee, remaining, filter );    // 0x004640b8
      return;
   }
   armor->curBits = armor->maxBits;                              // 0x004640c0
   repair( armor->containee, remaining, filter );       // 0x004640d0
}

//---------------------------------------------------------------------------------------------
// 0x004640e0  "chargeShotAndMarkBothUsed" -- 71 real bytes, ending 0x00464127 (`ret 4`).
//
// *** THE CALL SITE IS VIRTUAL AND THIS IS ITS ONLY TARGET. ***  0x0040ea25..0x0040ea2a is `mov
// eax,[ebp-8] ; mov ecx,[eax] ; call [ecx+0x10]` on the Vehicle+0x234 damage object. That
// object's vtable is 0x006cd0d4 and slot +0x10 there is 0x004640e0. The BASE vtable 0x006d9258
// holds the same pointer at +0x10 (inc/ssDamageCtor.h:84: "the two vtables agree at slots +0x08,
// +0x0c and +0x10 (0x00463b7c, 0x00463ee8, 0x004640e0 in both)"), and those are the only two
// writers of that slot (ssDamageCtor.h:79). So the dispatch has exactly one possible target; it
// is now a real virtual member (Damage::applyToEntry, slot +0x10) and the call sites dispatch
// through the compiler's vptr.
//
// THE GHIDRA NAME IS WRONG. Nothing is charged and no shot is involved: it moves `amount` of hit points
// out of an entry's sub-record and its owner, and latches two "touched" bytes, bumping a counter on the
// damage object once per NEWLY touched record.
//
//     eax damage   edx entry   [esp+4] amount (float, callee pops: `ret 4`)
//
// THE SUB-RECORD POINTER IS RE-READ FOUR TIMES (0x004640e3, 0x004640ef, 0x004640fd, 0x0046410c)
// and [sub+0] twice more; reproduced as re-reads.  THE TWO LATCHES ARE INDEPENDENT: the owner's
// +0x21 is tested and set first, then the entry's own, and each bumps +0x58 on its own.
//
//@WRITTEN 0x004640e0 Damage::applyToEntry
void Damage::applyToEntry( Damage::Component *entry, float amount )   // Damage vtable +0x10
{
   entry->armor->cur -= amount;                                       // 0x004640e3  fld amount ; fsubr
   entry->armor->containee->curHits -= amount;                        // 0x004640ef

   if( !entry->armor->containee->changed )                          // 0x00464107
   {
      changedCount++;                                                      // 0x00464109
      entry->armor->containee->changed = 1;                         // 0x00464111
   }

   if( !entry->changed )                                              // 0x0046411a
   {
      changedCount++;                                                      // 0x0046411c
      entry->changed = 1;                                             // 0x0046411f
   }
}

//---------------------------------------------------------------------------------------------
// 0x00464128  "rebuildEntryCache" -- 494 real bytes, `ret 4`.  THE DISTRIBUTION.
// __fastcall( EAX = damage (Vehicle+0x234), EDX = the SimDamageEvent, ECX = partId ), [ebp+8] the
// amount (the arc-scaled damage 0x00473185 pushes).  Returns AL = damage+0x07.
//
//     0x0046413a  +0x06 dirty -> vtbl+0x00 ; 0x0046414d  +0x38 = 0
//     0x00464150  key = partId == -1 ? info+0x0c : partId ; shape as in 0x00464318
//     0x004641ad  ctx = ev+0x2c > 0 (jle, signed) ? findEntryByIdInGlobalTable( ev+0x2c ) : 0
//     0x004641bf  +0x07 = 0 ; marks = new[]( regions*4 ) ; memset 0   (one int per region)
//     0x004642eb  for k < info+0x14 (re-read each pass):
//                   m = [info+0x1c] + k*0x2c + 0x28 ; node = shape ? movsx word : -1
//                   for j < damage+0x18, mark = &marks[j]:
//                     region+0x24 == key && region+0x2c == node && *mark == 0 ->
//                       *mark = 1 ; e = region ; while e+0x20 (destroyed): p = e+0x10,
//                       p == -1 -> skip ; e = entries[p] (Damage+0x34)
//                       count = info+0x14, 0 -> 1 (0x004642ae) ;
//                       vtbl+0x08( damage, e, ctx, amount, ev+0x28 (type), count )
//     0x004642ff  delete[] marks ; return +0x07
