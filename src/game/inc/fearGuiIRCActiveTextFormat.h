#ifndef _H_SIMGUIGUIIRCACTIVETEXTFORMAT
#define _H_SIMGUIGUIIRCACTIVETEXTFORMAT

#include <ssShellControls.h>

#define SS_IRC_ACTION_CAPACITY 256

namespace SimGui
{
class GuiIRCActiveTextFormat : public GuiTextFormat
{
   typedef GuiTextFormat Parent;
   char action[SS_IRC_ACTION_CAPACITY];

public:
   DECLARE_PERSISTENT( GuiIRCActiveTextFormat );
   GuiIRCActiveTextFormat();
   ~GuiIRCActiveTextFormat();

   void onMouseDown(const Event &);
   bool isClickable();
   void setStateOver(bool);
   void setClickAction(const char *);
   void onRender(GFXSurface *, Point2I, const Box2I &);
};

}
#endif
