//----------------------------------------------------------------------------
//
// Description 
//    
// $Workfile$
// $Revision$
// $Author  $
// $Modtime $
//
//----------------------------------------------------------------------------

#include <windows.h>
#include <sim.h>

#include "simConsolePlugin.h"
#include "LSPlugin.h"
#include "LSEditor.h"
#include "simCanvas.h"
#include "simGame.h"

//----------------------------------------------------------------------------

//@WRITTEN 0x00604108 LSPlugin::init
void LSPlugin::init()
{
   console->printf("LSPlugin");
   console->addCommand(LSCreate,          "LSCreate",            this);
   console->addCommand(LSRules,           "LSRules",             this);
   console->addCommand(LSTextures,        "LSTextures",          this);
   console->addCommand(LSScript,          "LSScript",            this);
   console->addCommand(LSApplyTextures,   "LSApplyTextures",     this);
   console->addCommand(LSApplyLandScape,  "LSApplyLandScape",    this);
   console->addCommand(LSEdit  ,          "LSEditor",            this);
}

//----------------------------------------------------------------------------

const char *LSPlugin::consoleCallback(CMDConsole*,int id,int argc,const char *argv[])
{
   LSEditor *pLSE = NULL;
   LSMapper *pLSM = NULL;

   if ( SimObject* obj = manager->findObject("LandScapeMapper") )
      pLSM = dynamic_cast<LSMapper*>(obj);

   if ( SimObject* obj = manager->findObject("LandScapeEditor") )
      pLSE = dynamic_cast<LSEditor*>(obj);

   switch(id)
   {
      case LSCreate:
         if ( pLSM )
         {
            console->printf("LSCreate: LandScapeMapper object already exists");
            break;
         }
			{
            SimTerrain *terrain = NULL;
            SimObject *obj = manager->findObject( SimTerrainId );
            if ( obj )
               terrain = dynamic_cast<SimTerrain*>(obj);
            if ( !terrain )
            {
               console->printf("LSCreate: Could not find object with SimTerrainId");
               break;
            }

				pLSM = new LSMapper;
			   manager->addObject(pLSM);
				manager->assignName(pLSM,"LandScapeMapper");
            pLSM->create( terrain );
 			}
			break;

      case LSRules:
         if ( !pLSM )
         {
            console->printf("LSRules: Must first exec LSCreate");
            break;
         }
         if ( argc == 2 )
         {
            if ( !pLSM->setRules( argv[1] ) )
               console->printf(avar("LSRules: Could not load rules %s",argv[1]));
         }
         else
            console->printf("LSRules terrain.rules.dat");
         break;

      case LSTextures:
         if ( !pLSM )
         {
            console->printf("LSRules: Must first exec LSCreate");
            break;
         }
         if ( argc == 3 )
         {
            if ( !pLSM->setTextures( argv[1], argv[2] ) )
               console->printf(avar("LSRules: Could not load texture files %s, %s",argv[1],argv[2]));
         }
         else
            console->printf("LSRules terrain.dml terrain.grid.dat ");
         break;

      case LSScript:
         if ( !pLSM )
         {
            console->printf("LSRules: Must first exec LSCreate");
            break;
         }
         if ( argc == 2 )
         {
            if ( !pLSM->setScript( argv[1] ) )
               console->printf("LSScript: execScript(%s) failed", argv[1]);
         }
         else 
            console->printf("LSScript: script.pls");
         break;

      case LSApplyTextures:
         if ( !pLSM )
         {
            console->printf("LSApplyTextures: Must first exec LSCreate");
            break;
         }
         if ( !pLSM->applyTextures() )
            console->printf("LSApplyTextures: error!  Are rules.dat, grid.dat and terrain.dml loaded?");
         // original: no success arm; Starsiege has no TerrainFile to rebuild
         break;

      case LSApplyLandScape:
         if ( !pLSM )
         {
            console->printf("LSApplyLandScape: Must first exec LSCreate");
            break;
         }
         if ( !pLSM->applyLandScape() )
            console->printf("LSApplyLandScape: error!  is script.pls loaded?");
         // original: no success arm, as above
         break;

      case LSEdit:
         if ( !pLSM )
         {
            console->printf("LSDlg: Must first exec LSCreate");
            break;
         }
         if ( pLSE )
         {
            console->printf("LSDlg: LSEditor object already exists");
            break;
         }
         if ( argc == 2 )
         {
            SimCanvas *sc = dynamic_cast<SimCanvas*>(manager->findObject(argv[1]));
            if (!sc)
            {
               console->printf("LSDlg: %s SimCanvas not found",argv[1]);
               break;
            }
            pLSE = new LSEditor();
            if ( !pLSE->create( sc, pLSM, pLSM->getLandScape(), false ) )
            {
               console->printf("LSDlg: Trouble initializing LandScape Editor");
               break;
            }
			   manager->addObject(pLSE);
				manager->assignName(pLSE,"LandScapeEditor");
         }
         else
            console->printf("LSDlg: SimCanvas");
         break;
   }
   return 0;
}
