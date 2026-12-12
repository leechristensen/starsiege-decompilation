#ifndef _SS_CHAT_SCHEDULER_H_
#define _SS_CHAT_SCHEDULER_H_

#include <simBase.h>
#include <simEv.h>
#include <soundFX.h>
#include <chatEvent.h>
#include <channelEvent.h>

#define SS_CHAT_SCHEDULER_TICK_PERIOD_SECONDS          2.0f
#define SS_CHAT_SCHEDULER_CENSOR_PREFERENCE            "$pref::ChatCensor"
#define SS_CHAT_SCHEDULER_RECENT_TEXT_LIMIT            30

class ChatScheduler : public SimObject
{
   typedef SimObject Parent;

public:
   class ChatChannel
   {
   public:
      Int32 eventKey;
      Int32 activeSoundHandleLimit;
      Int32 pendingChatEventLimit;
      bool blocked;
      VectorPtr<ChatEvent *> pendingEvents;
      Vector<SFX_HANDLE> soundHandles;

      ChatChannel( Int32 key )
      {
         eventKey = key;
         activeSoundHandleLimit = SS_CHANNEL_INITIAL_ACTIVE_SOUND_HANDLE_LIMIT;
         pendingChatEventLimit = SS_CHANNEL_INITIAL_PENDING_CHAT_EVENT_LIMIT;
         blocked = false;
      }
   };

   VectorPtr<ChatEvent *> recentTextEvents;
   VectorPtr<ChatChannel *> channels;
   bool playerPscDeleteNotifyRegistered;

private:
   friend class PlayerPacketStreamClient;
   bool processTickEvent( const SimMessageEvent *event );
   bool processChannelEvent( const ChannelEvent *event );
   void stopAndReleaseAllSounds();

   // pending ChatEvents, plays SFX, records text and calls one of
   // GuiChatRecieve::load / HudMtrChatRecieve::load. Their owner
   // implementations own the primary and fallback display paths.
   void playChatVoice( ChatChannel *channel );

public:
   ChatScheduler();
   ~ChatScheduler();
   DECLARE_PERSISTENT( ChatScheduler );
   bool scheduleChatEvent( const ChatEvent *event );

   virtual bool processEvent( const SimEvent *event );
   virtual void onRemove();
   virtual void onGroupAdd();
   virtual void onDeleteNotify( SimObject *object );

   static ChatScheduler *find( SimManager *manager );      // manager->findObject( ChatSchedulerId ); defined where FearDcl.h is in scope
};


#endif
