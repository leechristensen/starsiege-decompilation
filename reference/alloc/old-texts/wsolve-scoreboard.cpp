// game/code/PlayerManager.cpp lines 542-716, as before the commit "2026-12-03 PlayerManager::buildScoreboardColumns matches: one n, for( n = 1; ; ) header loops"; read by scripts/test_alloc.py (section_wsolve_known)
{
   for( Int32 i = 0; i < playerReps.size(); i++ )
   {
      PlayerRep *to = playerReps[ i ];
      PlayerInfoEvent *out = new PlayerInfoEvent( to->id, rep->id, rep->name, rep->squad, rep->team );   // 0x0041d2e0..0x0041d303
      manager->postCurrentEvent( out );                                                                // 0x0041d317
   }
}

//-----------------------------------------------------------------------------------------------
// buildScoreboardColumns -- 0x0041d32c.
//
//     freeScoreboardTables();
//     for (n = 1; ; n++) {
//         sprintf(buf, "$ScoreBoard::PlayerColumnHeader%d", n);      ; fmt at 0x006cb9fc
//         s = getVariable(gConsole, buf);
//         <stop when the variable is empty>
//         push a new char[] copy onto the player header vector;
//         if (playerHeaders.count >= 0x31) break;                    ; HARD CAP OF 49
//     }
//     playerColumnCount = playerHeaders.count;
//     for each client: client->scoreCells.resizeTo(playerColumnCount);
//     if (ds:0x006cace8) { <the same again for the team columns> }
//
// THE 49 CAP IS A LITERAL `cmp edx,0x31` and is kept: a scoreboard configured with more columns
// stops at 49 rather than growing.  The variables are numbered from ONE, not zero.
//
// [SUPERSEDED round 7E: the pass is now gated on g_ssTeamsEnabled = ds:0x006cace8; see the body.]
// The trailing team pass is gated on a global byte at 0x006cace8 whose writer has not been found.
// It is reproduced UNCONDITIONALLY here and the divergence is stated rather than hidden: with the
// gate unknown, skipping the pass would leave the team columns permanently empty, and there is no
// evidence the gate is normally clear.  If that global turns out to be a mode flag, this is where
// to put it.
//
// `$ScoreBoard::TeamColumnHeader%d` is the real string from the image, checked before it was used
// -- it sits beside the player one in .data.  Two MORE variables live there and are NOT read here:
// `ScoreBoard::PlayerColumnFunction%d` and `ScoreBoard::TeamColumnFunction%d`, both without the
// leading `$`.  So each column also carries a FUNCTION, presumably evaluated per row to produce the
// cell.  That half of the model has not been read and is what the empty cells are waiting for.
//
// OPEN: 164/184 (layout 184). Player resize loop: original loads the vector data, then playerColumnCount (edx), then indexes [eax+esi*4]; ours indexes first. ssm try: this-> forms, (Int32) cast, headers.size(), named rep local: no change.  Second pass: *( begin() + i ), address()[i], a block-local count (-16): no change.
// Third pass: `int n` declared in each of the two blocks gives every instruction (layout 184/184, exact 164): the frame
// differs.  The original has ONE n that stays on the stack (frame 0x108 against our two slots); a single non-volatile `int n`
// takes a register (142).  The `volatile` that kept one stack slot (exact 183) is gone: it was a stand-in.
// OPEN (pass 4, opus): class 4, 164/184 (layout 184).  Tried: one function-level `int n` declared before s, after buf, or
// before buf, assigned `n = 1` in each block (all 142, 564 bytes: n takes a register); the function's `i` reused for both
// counts (141); `for( int n = 1; ; ) { .. if( size >= 0x31 ) break; }` for either or both loops (151, both: 182); the
// first block as `if( 1 ) { .. }` and the second wrapped in its own `{ }` (no change).
// OPEN (pass 5, opus): bytes-first reading agrees with the body (do/while into the body, the vector's `lea edi` before strnew,
// `&teamScoreCells[ i ]` recomputed each pass, the send loop).  One stack slot for n in both loops while EBX/ESI/EDI/EBP are all
// taken (this, s, the vector, strnew's copy): no new form tried beyond pass 4's.
// OPEN (pass 6, opus): one memory n is the whole difference: a function-level `int n;` after buf with `(void) &n;` (n = 1 in
// each block) MATCH, and so does a function-level `struct { int v; } n;` (n.v = 1, n.v++): an aggregate here gives the
// original exactly (`mov [esp],1; mov edx,[esp]; inc DWORD PTR [esp]`); one struct per block: 164, as now.  No real class
// type fits a column number passed to `%d` with `++`: darkstar's 4-byte classes are BitSet32/16 (no ++, unsigned) and
// iterators.  Left: which real form keeps one function-level counter in memory.
// OPEN (pass 7, opus): 164/184 (184 layout: only the frame).  `alloc --table` with one function-level `int n;` (n = 1 in each
// block): n 4 uses ranks #3 and takes EDI over two strnew temporaries (3.03, EBP in ours); the original needs n below
// them.  `int n = 1;` at the top for the first loop, `n = 1;` in the team block, declared before or after buf: 118/142.
//@WRITTEN 0x0041d32c PlayerManager::buildScoreboardColumns
void PlayerManager::buildScoreboardColumns()
{
   Int32 i;

   freeScoreboardTables();

   const char *s;
   char buf[256];
   {
      int n = 1;
      do
      {
         sprintf( buf, "$ScoreBoard::PlayerColumnHeader%d", n++ );

         s = Console->getVariable( buf );
         if( !s || !*s )
            break;

         playerColumnHeaders.push_back( strnew( s ) );
      } while( playerColumnHeaders.size() < 0x31 );
   }

   playerColumnCount = playerColumnHeaders.size();

   if( playerColumnCount )
      for( i = 0; i < playerReps.size(); i++ )    // R3: the rep vector, as shipped
         playerReps[i]->scoreCells.resizeTo( playerColumnCount );

   // 0x0041d421 `mov al,ds:0x6cace8 ; test al,al ; je 0x41d50a` skips the whole team pass
   // (headers, count, cell resize) straight to the send loop; the byte is g_ssTeamsEnabled.
   if( g_ssTeamsEnabled )
   {
      int n = 1;
      do
      {
         sprintf( buf, "$ScoreBoard::TeamColumnHeader%d", n++ );

         s = Console->getVariable( buf );
         if( !s || !*s )
            break;

         teamColumnHeaders.push_back( strnew( s ) );
      } while( teamColumnHeaders.size() < 0x31 );

      teamColumnCount = teamColumnHeaders.size();

      if( teamColumnCount )
         for( i = 0; i < TeamScoreCellTables; i++ )
            teamScoreCells[i].resizeTo( teamColumnCount );
   }

   // 0x0041d50a..0x0041d529: push the new column model to every connected client.
   for( i = 0; i < playerReps.size(); i++ )
      sendScoreboardColumns( playerReps[i]->id );
}

// 0x0041d538: both loops post one event even when their column count is zero.  The shipped loop tests start + taken
// against the count BEFORE advancing start, so the event's taken is read twice and start moves only when the loop goes round again.
//@WRITTEN 0x0041d538 PlayerManager::sendScoreboardColumns
void PlayerManager::sendScoreboardColumns( int destId )
{
   Int32 start = 0;
   for( ;; )
   {
      ScoreColumnInfoEvent *ev = new ScoreColumnInfoEvent( destId, this, true, start );
      manager->postCurrentEvent( ev );
      if( ev->taken + start < playerColumnCount )
         start += ev->taken;
      else
         break;
   }
   start = 0;
   for( ;; )
   {
      ScoreColumnInfoEvent *ev = new ScoreColumnInfoEvent( destId, this, false, start );
      manager->postCurrentEvent( ev );
      if( ev->taken + start < teamColumnCount )
         start += ev->taken;
      else
         break;
   }
   PlayerRep *target = findEntryById( destId );
   if( target )
      target->scoreCellSeq = -1;
}

// 0x0041d5e8, 72 B.  The client's half of a scoreboard row (arm 0x460): a player row replaces the named rep's score cells, a team row
// (only when teams are on, ds:0x006cace8) one of the four team rows.  An unknown player id is dropped.
//@WRITTEN 0x0041d5e8 PlayerManager::copyScoreboardNamesForEvent
void PlayerManager::copyScoreboardNamesForEvent( const ScoreRowInfoEvent *ev )
{
   if( ev->isPlayerRow )                                   // 0x0041d5eb
   {
      PlayerRep *rep = findEntryById( ev->rowId );         // 0x0041d5f4
      if( rep )                                            // 0x0041d5f9
         ev->copyNamesIntoPointerArray( &rep->scoreCells );   // 0x0041d605 rep + 0xcc
   }
   else if( g_ssTeamsEnabled )                             // 0x0041d60c ds:0x006cace8
      ev->copyNamesIntoPointerArray( &teamScoreCells[ ev->rowId ] );   // 0x0041d629 pm + 0x4a8 + rowId * 12
}

//@WRITTEN 0x0041d630 PlayerManager::sendUpdatedScoreboardRows
void PlayerManager::sendUpdatedScoreboardRows( Int32 id )
{
   PlayerRep *tgt = findEntryById( id );
   if( !tgt )
      return;
   updateScoreBoard();
   Int32 i;
   ScoreRowInfoEvent *ev;
   if( playerColumnCount )
      for( i = 0; i < playerReps.size(); i++ )
      {
         if( playerReps[i]->scoreCells.version > tgt->scoreCellSeq )
         {
