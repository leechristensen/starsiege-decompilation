//---------------------------------------------------------------------------
//
// $Workfile:   remapskins.cpp  $
// $Version$
// $Version$   1.0
// Description:  Remaps the 24-bit skin bmp's in the current directory to
//               8-bit bmps using the skins.ipl phoenix palette
//
//---------------------------------------------------------------------------

#include <windows.h>
#include <dir.h>
#include <base.h>
#include <streams.h>
#include <coreRes.h>
#include <tVector.h>
#include <g_bitmap.h>
#include <g_pal.h>
#include <stringtable.h>
#include <commctrl.h>

StringTable stringTable;

#define PALETTE      "skins.ipl"
#define ESTIMATE     "Time remaining: %5.1f second(s)"
#define CURRENT      "Remapping: %s"

static const char *szAppName   = "Starsiege Skin Remaper";
static const char *szClassName = "SSRemaper";
static const char *paletteName = PALETTE;
static GFXPalette *palette = NULL;
static HINSTANCE hInstance = NULL;
static HWND hWnd = NULL;
static HWND hProgress = NULL;
static HWND hEstimate = NULL;
static HWND hCurrent = NULL;
static HWND hButton = NULL;
static float startTime = 0;
static bool done = false;
static VectorPtr<char*> bitmaps;
static VectorPtr<char*> palettes;
static float totalBitmaps;
static float currentBitmap;
static float progress;

//------------------------------------------------------------------------------
bool yield()
{
   MSG msg;

   if (PeekMessage(&msg, NULL, 0, 0, PM_NOREMOVE))
   {
      // Check for exit. (ignore, let main loop handle it)
      if (msg.message == WM_QUIT)
      {
         return false;
      }

      if(PeekMessage(&msg, NULL, 0, 0, PM_REMOVE))
      {
         // Normal translate/dispatch
         TranslateMessage(&msg);
         DispatchMessage (&msg);
      }
   }

   if (totalBitmaps)
   {
      float elapse = GetTickCount()-startTime;
      float estimate = totalBitmaps*elapse/(currentBitmap+progress);
      estimate -= elapse;
      estimate /= 1000.0f;    // ms to seconds
      SendMessage(hEstimate, WM_SETTEXT, 0, (LPARAM)avar(ESTIMATE, estimate));
   }

   return (true);
}

//------------------------------------------------------------------------------
void findBitmaps()
{
   struct ffblk ffblk;

   bool done = findfirst("*.bmp", &ffblk, 0);
   while (!done)
   {
      bitmaps.push_back(strnew(ffblk.ff_name));
      done = findnext(&ffblk);
   }

   SendMessage(hProgress,
      PBM_SETRANGE, 0, MAKELPARAM(0, bitmaps.size()));
   SendMessage(hProgress, PBM_SETSTEP, (WPARAM)1, 0);
   if (!bitmaps.size())
      SendMessage(hProgress, PBM_STEPIT, 0, 0);

   UpdateWindow(hWnd);
   totalBitmaps = bitmaps.size();
}


//------------------------------------------------------------------------------
bool processBitmaps()
{
   GFXBitmap  *bitmap, *eightBit;

   static bool message = false;

   if (bitmaps.size())
   {
      // Update the window
      SendMessage(hCurrent,
         WM_SETTEXT, 0, (LPARAM)avar(CURRENT, bitmaps[0]));
      UpdateWindow(hWnd);

      bitmap = GFXBitmap::load(bitmaps[0]);

      if (bitmap && bitmap->bitDepth == 24)
      {
         eightBit = GFXBitmap::create(bitmap->width, bitmap->height);

         if (eightBit)
         {
            BYTE *src, *dst, r, g, b;

            src = bitmap->pBits;
            dst = eightBit->pBits;

            eightBit->paletteIndex = palette->palette[0].paletteIndex;

            for (int c = 0; c < bitmap->imageSize / 3; c ++)
            {
               b = *src ++;
               g = *src ++;
               r = *src ++;

               *dst ++ = palette->GetNearestColor(r, g, b);

               if (c && !(c % 1024))
               {
                  progress = float(c) / float(bitmap->imageSize / 3);

                  if(!yield())
                  {
                     return (true);
                  }
               }
            }

            if (!eightBit->write(bitmaps[0]))
            {
               MessageBox(0, avar("Can't write file: %s", bitmaps[0]),
                  "Error", MB_OK | MB_ICONASTERISK);
            }

            currentBitmap += 1.0f;
         }
         else
         {
            totalBitmaps -= 1.0f;
         }

         delete eightBit;
      }

      SendMessage(hProgress, PBM_STEPIT, 0, 0);
      UpdateWindow(hWnd);

      delete bitmap;
      delete bitmaps[0];
      bitmaps.pop_front();
   }

   if (message == false && bitmaps.size() == 0)
   {
      message = true;

      SendMessage(hEstimate,
         WM_SETTEXT, 0, (LPARAM)avar(ESTIMATE, 0));
      SendMessage(hCurrent,
         WM_SETTEXT, 0, (LPARAM)avar(CURRENT, "done."));

      UpdateWindow(hWnd);
   }

   return (bitmaps.size() == 0);
}


//------------------------------------------------------------------------------
bool initWindow(HWND hWnd)
{
   RECT  rcClient;
   int   cyVScroll = GetSystemMetrics(SM_CYVSCROLL);

   GetClientRect(hWnd, &rcClient);

   hProgress = CreateWindowEx(0,
                              PROGRESS_CLASS,
                              (LPSTR)NULL,
                              WS_CHILD | WS_VISIBLE,
                              rcClient.left,
                              rcClient.bottom - cyVScroll,
                              rcClient.right, cyVScroll,
                              hWnd,
                              (HMENU)0,
                              hInstance,
                              NULL);

   hEstimate = CreateWindow("STATIC",
                            "Time remaining:",
                            WS_CHILD | WS_VISIBLE | SS_LEFTNOWORDWRAP,
                            rcClient.left + 10,  15,
                            rcClient.right - 80, 15,
                            hWnd,
                            0,
                            hInstance,
                            NULL);

   hCurrent = CreateWindow("STATIC",
                           avar(CURRENT, ""),
                           WS_CHILD | WS_VISIBLE | SS_LEFTNOWORDWRAP,
                           rcClient.left + 10,  35,
                           rcClient.right - 80, 20,
                           hWnd,
                           0,
                           hInstance,
                           NULL);

   hButton = CreateWindow("BUTTON",
                          "Quit",
                          WS_CHILD | WS_VISIBLE | BS_PUSHBUTTON,
                          rcClient.right - 70, 20,
                          60, 30,
                          hWnd,
                          0,
                          hInstance,
                          NULL);

   UpdateWindow(hWnd);
   return (true);
}


//------------------------------------------------------------------------------
long FAR PASCAL WndProc( HWND hWnd, unsigned message, WPARAM wParam, LPARAM lParam)
{
   switch (message)
   {
      case WM_CREATE:
      {
         startTime = GetTickCount();

         if (!initWindow(hWnd))
         {
            return (-1);
         }
         findBitmaps();
         break;
      }

      case WM_COMMAND:
      {
         if ((HWND)lParam == hButton)
         {
            done = true;
         }
         break;
      }

      case WM_DESTROY:
      {
         PostQuitMessage(0);
         break;
      }

      default:
         return DefWindowProc(hWnd, message, wParam, lParam);
   }
   return (0L);
}


//------------------------------------------------------------------------------
bool initClass( HINSTANCE hInst )
{
   WNDCLASSEX wc;
   hInstance = hInst;
   wc.cbSize         = sizeof(WNDCLASSEX);
   wc.style          = CS_HREDRAW | CS_VREDRAW;
   wc.lpfnWndProc    = WndProc;
   wc.cbClsExtra     = 0;
   wc.cbWndExtra     = 0;
   wc.hInstance      = hInstance;
   wc.hIcon          = LoadIcon( hInstance, MAKEINTRESOURCE(1));
   wc.hCursor        = LoadCursor( NULL, IDC_ARROW );
   wc.hbrBackground  = (HBRUSH)(COLOR_WINDOW);
   wc.lpszMenuName   = NULL;
   wc.lpszClassName  = szClassName;
   wc.hIconSm        = LoadIcon( hInstance, MAKEINTRESOURCE(2));

   return RegisterClassEx( &wc );
}


//------------------------------------------------------------------------------
int WINAPI WinMain( HINSTANCE hInstance, HINSTANCE, LPSTR lpCmdLine, int nCmdShow)
{
   MSG   msg;

   UNREFERENCED_PARAMETER(lpCmdLine);
   UNREFERENCED_PARAMETER(nCmdShow);

   // We must call this to ensure the common controls are setup for
   // this application
   InitCommonControls();

   if (!initClass(hInstance))
      return (false);

   hWnd = CreateWindow(
               szClassName,
               szAppName,
               WS_OVERLAPPEDWINDOW,
               CW_USEDEFAULT,
               CW_USEDEFAULT,
               450, 110,
               NULL,             // hWnd parent
               NULL,             // hMenu
               hInstance,        // this instance
               NULL
               );
   if (!hWnd)
   {
      return (false);
   }

   ShowWindow(hWnd, SW_SHOW);

   palette = GFXPalette::load(paletteName);
   if (!palette)
   {
      MessageBox(hWnd,
         avar("Can't load palette: %s", PALETTE), "Error", MB_OK | MB_ICONSTOP);
      return (false);
   }
   palette->allowedColorMatches.set(0, 254);

   while (!done)
   {
      if (PeekMessage(&msg, NULL, 0, 0, PM_REMOVE))
      {
         // Check for exit.
         if (msg.message == WM_QUIT)
         {
            return (false);
         }

         // Normal translate/dispatch
         TranslateMessage(&msg);
         DispatchMessage (&msg);
      }
      processBitmaps();
   }

   delete palette;
   return (true);
}

