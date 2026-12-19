//----------------------------------------------------------------------------
// Launch: starts the program its command line names and returns.
//----------------------------------------------------------------------------

#include <windows.h>

int WINAPI WinMain( HINSTANCE, HINSTANCE, LPSTR lpCmdLine, int )
{
   STARTUPINFO si = { 0 };
   PROCESS_INFORMATION pi = { 0 };

   si.cb = sizeof( STARTUPINFO );
   si.lpReserved = NULL;
   si.lpReserved2 = NULL;
   si.cbReserved2 = 0;
   si.lpDesktop = NULL;
   si.dwFlags = 0;

   if( CreateProcess( NULL, lpCmdLine, NULL, NULL, FALSE, NORMAL_PRIORITY_CLASS,
         NULL, NULL, &si, &pi ) )
      return 0;
   else
      return 1;
}
