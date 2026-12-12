#ifndef _H_FEARGUIIRCVIEW
#define _H_FEARGUIIRCVIEW

#include <tfifo.h>
#include <ircclient.h>
#include <simguiactivectrl.h>
#include <fearguiircactivetextformat.h>

namespace SimGui
{
class GuiIRCView : public ActiveCtrl
{
   private :
      typedef ActiveCtrl Parent;

      class Message
      {
         public :
            Message                *next;
            GuiIRCActiveTextFormat *msg;

            Message();
            ~Message();
      };

      IRCClient                *objIRCClient;       // manager object id 0x2e
      Int32                     iMouseTag;
      bool                      fEnabled;
      FIFO<Message>             messages;          // .0x1d3

      void parseEmbeddedCmds(GuiIRCActiveTextFormat *, const char *);

   public :
       GuiIRCView();
      ~GuiIRCView();

      void onMouseDown (const SimGui::Event &);
      void onMouseMove (const SimGui::Event &);
      void onMouseLeave(const SimGui::Event &);

      Int32 getMouseCursorTag();
      void  onWake();
      void  onRemove();
      void  clear();
      void  enable(bool);
      void  addMessage(const char *);
      void  onRender(GFXSurface *sfc, Point2I, const Box2I &);

      DECLARE_PERSISTENT(GuiIRCView);
};
};

#endif
