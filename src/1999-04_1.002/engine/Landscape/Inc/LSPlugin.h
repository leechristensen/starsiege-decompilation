//----------------------------------------------------------------------------


//----------------------------------------------------------------------------

#ifndef _LSPLUGIN_H_
#define _LSPLUGIN_H_

//----------------------------------------------------------------------------

class LSPlugin: public SimConsolePlugin
{
	enum CallbackID
	{
		LSCreate,            // to create a new LS object
		LSRules,             // to set a different terrain rules
		LSTextures,          // to set different textures
		LSScript,            // to set different landscape
      LSApplyTextures,     // to apply textures to terrain
      LSApplyLandScape,    // to apply LandScape to terrain
      LSEdit,              // to bring up a pls editor dialog
	};

public:
	void init();
	const char *consoleCallback(CMDConsole*,int id,int argc,const char *argv[]);
};

#endif   // _LSPLUGIN_H_
