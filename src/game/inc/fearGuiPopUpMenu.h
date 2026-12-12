#ifndef _H_FEARGUIPOPUPMENU
#define _H_FEARGUIPOPUPMENU

#include <simguictrl.h>
#include <simresource.h>

class GFXFont;

namespace SimGui
{
// Define these outside of the class to shorten references
enum FLAGS
{
   MENU_STRING    = BIT(0),
   MENU_CHECKED   = BIT(1),
   MENU_DISABLED  = BIT(2),
   MENU_SEPARATOR = BIT(3),
};

class GuiPopUpMenu : public Control
{
   private :
      typedef Control Parent;

      class MenuEntry
      {
         public :
            DWORD       dwFlags;
            DWORD       dwTag;
            bool        fTargeted;
            const char *lpszText;
            Point2I     offset, extent;

            MenuEntry();
            ~MenuEntry();
      };

      Resource<GFXBitmap>  rsCheck, rsCheckHL, rsCheckDS;
      Resource<GFXFont>    rsFont, rsFontHL, rsFontDS;
      Point2I              pos, ext;
      Vector<MenuEntry *>  menuItems;

   public :
       GuiPopUpMenu();
      ~GuiPopUpMenu();

      void onWake();
      bool inHitArea(const Point2I &);
      void onMouseMove(const Event &);
      void onMouseDragged(const Event &);
      void onRightMouseDragged(const Event &);
      void onMouseUp(const Event &);
      void onRightMouseUp(const Event &);
      void setPos(const Point2I &);
      void appendMenu(DWORD, DWORD dwTag = 0, LPCTSTR lpszText = NULL);
      void onRender(GFXSurface *, Point2I, const Box2I &);

      DECLARE_PERSISTENT(GuiPopUpMenu);
};
};

#endif