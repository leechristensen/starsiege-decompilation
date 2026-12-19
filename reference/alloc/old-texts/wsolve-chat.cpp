// game/code/ssChatPlugin.cpp lines 15-370, as before the commit "2026-12-03 ChatPlugin::consoleCallback: MATCH, else-delete forms and Say's break test"; read by scripts/test_alloc.py (section_wsolve_known)
#include <windows.h>
#include <ctype.h>
#include <stdlib.h>
#include <string.h>
#include <ssTags.h>

#define SS_CHAT_COMMAND_WAVE_NAME_MAXIMUM 64
#define SS_CHAT_REPORTED_WAVE_NAME_MAXIMUM 512

extern Vehicle *ssFindLocalPlayerVehicle( SimManager *manager );

inline void ChatPlugin::postEventTo( SimEvent *event, int target )
{
   event->address.set( target, 0 );
   manager->postEvent( event, true );
}

//@WRITTEN 0x005509a4 ChatPlugin::init
void ChatPlugin::init()
{
   console->addCommand( Say, "say", this, 0 );
   console->addCommand( Say3D, "say3D", this, 0 );
   console->addCommand( SetChannel, "setChannel", this, 0 );
   console->addCommand( KillChannel, "killChannel", this, 0 );
   console->addCommand( FlushChannel, "flushChannel", this, 0 );
}

// OPEN: 697 of 1349 (774 layout-blind). esi/edi hold this/argc swapped: `(void) manager;` at the end gives 768/831 and makes arms 1 and 2
// OPEN: match apart from layout, so the original mentions manager once more than we do (natural use not found; not committed). Then arm 3
// OPEN: (killChannel) keeps atoi's argument copy on the stack where ours uses edi; a function-scope `Int32 channel` (original keeps it in
// OPEN: memory) gives 838 layout-blind with the (void). ssm try --probe, --alt on the atoi line run.
// OPEN (pass 2, opus): 699/862, 774 layout, unchanged.  The file-local ssFindPlayerManager is gone for the engine's PlayerManager::get( manager )
// (the same bytes at both sites).  Not reached: which statement carries the original's extra use of manager.
// OPEN (pass 3, opus): 773/862 (819): sweep d kept, killChannel as `if( key > MAX ) delete event; else { .. }` and flushChannel's server test as `!= manager` with the scheduler arm first; the same `!=` at configureChannel or killChannel loses 3.  Left: --class "the same callees in another order", an `add`/`fmul` only the original has.
// OPEN (pass 4, opus): 773/862 (819).  `alloc --scratch` #230 (killChannel's postEventTo second zero ECX against EDX, one
// request more in the original): the original homes postEventTo's event and &event->address there (`mov [ebp+S],ebx; mov
// eax,[ebp+S]; add eax,0x10; mov [ebp+S],eax`, a fresh `xor edx,edx` per zero) as it does in configureChannel; ours homes
// only the event.  The killChannel test as `<= MAX` with the delete in the else: 698/771.  The cut, not a shape found here.
// OPEN (pass 5, opus): 773/862 (819).  `--frame`: ours has four records more before flushChannel's Scheduler post (line 333):
// killChannel's Dispatcher postEventTo `<temp>` (#36 of 84), and flushChannel's `channel`, atoi `<temp>` and `new` `<temp>`
// (#53, #54, #37), all BELOW THE CUT, none in the original's frame (it keeps them in registers: fewer candidates above).
// Tried singly: flushChannel without `channel` (`event->eventKey = atoi( argv[1] );` after the new, either store first:
// 745/780), the same in killChannel (714/790), flushChannel's test as `== manager` with the Dispatcher arm first (774/786),
// killChannel's `<= MAX` (698/771), both (699/774).  Left: which of the 84 entries the original does not have.
// OPEN (pass 6, opus): 773/862 (819).  Both arms without `channel` together (`event->eventKey = atoi( argv[1] );`):
// 709/762.  Not reached: the other arms' locals one at a time as the cut's extra entries.
// OPEN (1.004, opus): 1.004 0x00553834 adds a return of a string after the Target and TargetTeam blocks (no tracked target); every frame offset is the target's, and the block after each new return takes EDX where the target has ECX (the return's mov eax restarts the round): manager's and channel's allocation unchanged, no evidence on the missing entry.
// OPEN (pass 7, opus): cut.  killChannel's code order in the original is `if( key <= MAX ) { posts } else delete event;` (the
// posts follow `ja`, the delete is last), which halves the posts' weights: that is why the original homes postEventTo's event
// and address there.  With that form (698/771) `this` falls to 3.086 under argc's 3.199 (ESI/EDI swap); the table rewrite
// `this` above argc gives 768/862: left then are killChannel's `channel` and atoi argument copy (c55/c56, 0.336, homed in the
// original, EDI in ours), flushChannel's `new` <temp> (EBX in the original, homed in ours) and flushChannel's branch sense.  So
// the original has `this` heavier than argc AND more entries at >= 0.336 before c55; neither found.  Kept the `> MAX` form
// (773/819) until they are.
// OPEN (pass 8, opus): 773/862 (819).  `--table` with the `<=` form: argc 3.20 = 9 mentions x 0.25 (the outer switch
// counts as 4 arms) + 11 x 0.13 (Say3D's then-arm, Say's ifs) + 1 x 0.07; this 3.09 = 1 + 3 x 0.13 + small ones.  One argc
// mention at 0.13 fewer, or one `this`/`manager` mention more at 0.13, puts this above argc.  Tried (with `<=`): Say's
// post as `if( messageName && strlen( messageName ) > MAX ) break; ssPostChatMessage( .. );` (the same output as `<=`
// alone, 698/771); the shapes climb on the `<=` body (650 variants) returns to the committed `>` form.
//@WRITTEN 0x00550a10 ChatPlugin::consoleCallback
const char *ChatPlugin::consoleCallback( CMDConsole *con, int id,
                                        int argc, const char *argv[] )
{
   if( manager->getId() == 0 )
      return "false";

   switch( id )
   {
      case Say:
      {
         if( argc < 2 )
            break;
         --argc;
         ++argv;
         Int32 recipient = atoi( *argv );
         Int32 channel;
         const char *messageName = 0;
         const char *text = 0;
         switch( recipient )
         {
            case 0:
            {
               if( !stricmp( *argv, "Target" ) )
               {
                  Vehicle *vehicle = ssFindLocalPlayerVehicle( manager );
                  if( vehicle && vehicle->trackedTarget )
                  {
                     Vehicle *target;
                     SimObject *tracked = vehicle->trackedTarget;
                     target = dynamic_cast<Vehicle *>( tracked );
                     if( target )
                        recipient = target->ownerClientId;
                     break;
                  }
               }
               else if( !stricmp( *argv, "TargetTeam" ) )
               {
                  Vehicle *vehicle = ssFindLocalPlayerVehicle( manager );
                  if( vehicle && vehicle->trackedTarget )
                  {
                     Vehicle *target;
                     SimObject *tracked = vehicle->trackedTarget;
                     target = dynamic_cast<Vehicle *>( tracked );
                     if( target )
                        recipient = target->team;
                     break;
                  }
               }
               else if( !stricmp( *argv, "MyTeam" ) )
               {
                  Vehicle *vehicle = ssFindLocalPlayerVehicle( manager );
                  if( vehicle )
                     recipient = vehicle->team;
                  break;
               }
               else if( recipient == 0 || !stricmp( *argv, "Everybody" ) )
               {
                  recipient = 0;
                  break;
               }
               // anything else falls into the neutral case
            }
            case IDSTR_TEAM_NEUTRAL: recipient = 0; break;
            case IDSTR_TEAM_YELLOW: recipient = 1; break;
            case IDSTR_TEAM_RED: recipient = 4; break;
            case IDSTR_TEAM_BLUE: recipient = 2; break;
            case IDSTR_TEAM_PURPLE: recipient = 8; break;
            default:
            {
               PlayerManager *players = PlayerManager::get( manager );
               if( !players )
                  return "false";
               Vector<PlayerRep *>::iterator entry = players->playerReps.begin();
               for( ; entry != players->playerReps.end(); ++entry )
               {
                  if( (*entry)->id == recipient )
                     break;
                  if( (*entry)->selectedVehicleDefinitionId == recipient )
                  {
                     recipient = (*entry)->id;
                     break;
                  }
               }
               if( entry == players->playerReps.end() )
                  return 0;
               break;
            }
         }
         --argc;
         ++argv;
         if( argc > 0 && isdigit( **argv ) )
         {
            channel = atoi( *argv );
            --argc;
            ++argv;
         }
         else
            return 0;
         const char *extension = strrchr( *argv, '.' );
         if( !( extension && !stricmp( extension, ".wav" ) ) )
         {
            text = *argv;
            --argc;
            ++argv;
         }
         if( argc > 0 )
            messageName = argv[ GetTickCount() % argc ];
         if( !messageName || strlen( messageName ) <= SS_CHAT_COMMAND_WAVE_NAME_MAXIMUM )
            ssPostChatMessage( manager, recipient, channel, text, messageName, 0.0f );
         break;
      }
      case Say3D:
      {
         if( argc >= 5 )
         {
         --argc;
         ++argv;
         Int32 recipient = atoi( *argv );
         Int32 channel;
         Int32 profileId;
         const char *messageName;
         const char *text = 0;
         switch( recipient )
         {
            case 0:
            case IDSTR_TEAM_NEUTRAL: recipient = 0; break;
            case IDSTR_TEAM_YELLOW: recipient = 1; break;
            case IDSTR_TEAM_RED: recipient = 4; break;
            case IDSTR_TEAM_BLUE: recipient = 2; break;
            case IDSTR_TEAM_PURPLE: recipient = 8; break;
            default:
            {
               PlayerManager *players = PlayerManager::get( manager );
               if( !players )
                  return "false";
               Vector<PlayerRep *>::iterator entry = players->playerReps.begin();
               for( ; entry != players->playerReps.end(); ++entry )
               {
                  if( (*entry)->id == recipient )
                     break;
                  if( (*entry)->selectedVehicleDefinitionId == recipient )
                  {
                     recipient = (*entry)->id;
                     break;
                  }
               }
               if( entry == players->playerReps.end() )
               {
                  Console->dbprintf( 1, "error: say3D: bad 'to' Id" );
                  return 0;
               }
               break;
            }
         }
         --argc;
         ++argv;
         if( isdigit( **argv ) )
            channel = atoi( *argv );
         else
         {
            Console->dbprintf( 1, "error: say3D: bad 'channel' number" );
            return 0;
         }
         --argc;
         ++argv;
         const char *extension = strrchr( *argv, '.' );
         if( !( extension && !stricmp( extension, ".wav" ) ) )
         {
            text = *argv;
            --argc;
            ++argv;
         }
         messageName = *argv;
         if( messageName && strlen( messageName ) > SS_CHAT_COMMAND_WAVE_NAME_MAXIMUM )
         {
            // The original reports 512 here despite checking a 64-byte limit.
            con->dbprintf( 1, "error: say3D: wave filename too long (%d max)",
                          SS_CHAT_REPORTED_WAVE_NAME_MAXIMUM );
            break;
         }
         --argc;
         ++argv;
         if( isdigit( **argv ) )
            profileId = atoi( *argv );
         else
         {
            Console->dbprintf( 1, "error: say3D: bad 'profile' id" );
            return 0;
         }
         --argc;
         ++argv;
         if( argc != 3 && argc != 1 )
            break;
         Point3F origin;
         if( argc == 3 )
         {
            origin.x = (float) atoi( argv[0] );
            origin.y = (float) atoi( argv[1] );
            origin.z = (float) atoi( argv[2] );
         }
         else
         {
            SimObject *object = manager->findObject( argv[0] );
            SimObjectTransformQuery query;
            if( object && object->processQuery( &query ) )
               origin = query.tmat.p;
            else
            {
               Console->dbprintf( 1, "error: say3D: unable to find object name: %s ", argv[0] );
               return 0;
            }
         }
         ssPostSpatialChatMessage( manager, recipient, channel, text, messageName, profileId, &origin );
         }
         else
            con->printf( "say3D(to, channel, \"message\", wav, profileid, [{x,y,z} | {simObject}] );" );
         break;
      }
      case SetChannel:
      {
         if( argc != 4 )
            break;
         ChannelEvent *event = new ChannelEvent;
         event->eventKey = atoi( argv[1] );
         event->activeSoundHandleLimit = (UInt8) atoi( argv[2] );
         event->pendingChatEventLimit = (UInt8) atoi( argv[3] );
         if( event->activeSoundHandleLimit >= 1 && event->activeSoundHandleLimit <= ( 1U << SS_CHANNEL_ACTIVE_SOUND_HANDLE_LIMIT_BITS )
          && event->pendingChatEventLimit >= 1 && event->pendingChatEventLimit <= ( 1U << SS_CHANNEL_PENDING_CHAT_EVENT_LIMIT_BITS )
          && (UInt32) event->eventKey <= SS_CHANNEL_EVENT_KEY_MAXIMUM )
         {
            event->operation = SS_CHANNEL_EVENT_CONFIGURE;
            if( SimGame::get()->getManager( SimGame::SERVER ) == manager )
            {
               postEventTo( event, ChatDispatcherId );
            }
            else
            {
               postEventTo( event, ChatSchedulerId );
            }
         }
         else
            delete event;
         break;
      }
      case KillChannel:
      {
         if( argc != 2 )
            break;
         Int32 channel = atoi( argv[1] );
         ChannelEvent *event = new ChannelEvent;
         event->eventKey = channel;
         event->operation = SS_CHANNEL_EVENT_BLOCK_OPERATION;
         if( (UInt32) event->eventKey > SS_CHANNEL_EVENT_KEY_MAXIMUM )
            delete event;
         else
         {
            if( SimGame::get()->getManager( SimGame::SERVER ) == manager )
            {
               postEventTo( event, ChatDispatcherId );
            }
            else
            {
               postEventTo( event, ChatSchedulerId );
            }
         }
         break;
      }
      case FlushChannel:
      {
         if( argc == 2 )
         {
            Int32 channel = atoi( argv[1] );
            ChannelEvent *event = new ChannelEvent;
            event->eventKey = channel;
            event->operation = SS_CHANNEL_EVENT_STOP_PLAYBACK;
            if( (UInt32) event->eventKey <= SS_CHANNEL_EVENT_KEY_MAXIMUM )
            {
               if( SimGame::get()->getManager( SimGame::SERVER ) != manager )
               {
                  postEventTo( event, ChatSchedulerId );
               }
               else
               {
                  postEventTo( event, ChatDispatcherId );
               }
               break;
            }
            delete event;
         }
         con->printf( "flushChannel(channel);" );
         break;
      }
   }
   return "false";
}

