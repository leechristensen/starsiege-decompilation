#ifndef _SSSERVERCONSOLEPLUGIN_H_
#define _SSSERVERCONSOLEPLUGIN_H_

//
// esBasePlugin.h -- ESBasePlugin, moved
// out of esBasePlugin.cpp (which defines its members) so that EarthSiegeGame::init can new it
// in the original position.
//
#include <types.h>
#include <simConsolePlugin.h>
#include <m_random.h>
#include <ssOrderList.h>
//

// The server console plugin's own fields.  The class is the one behind all the server command
// handlers; EarthSiegeGame::init (main.cpp) news it and registers it with registerPlugin, and
// init() adds the commands with `this` as their callback.  The constructor seeds the Random twice,
// Random(0x8377) then setSeed(GetTickCount()), so the compile-time seed is discarded.
// consoleCallback (esBasePlugin.cpp) is the one switch the commands dispatch through.
class ESBasePlugin : public SimConsolePlugin
{
  public:
   bool   m_showMem;
   bool   m_postProduction;              // "ESBasePlugin::postProduction"
   char   m_text[130];
   Random m_random;

   // The command ids registerServerCommands passes to addCommand (each read from its id load).
   // Ids 1, 13 and 24 have no name; they, playVoice (70) and loadSinglePlayMission (100) all index
   // the jump table's shared exit, which returns "true".
   enum CommandId
   {
      Cmd_initializeServer                     =   0,
      // 1    (no name registered; jump-table entry -> the shared exit)
      Cmd_resetPlayerManager                   =   2,
      Cmd_resetGhostManager                    =   3,
      Cmd_resetSimTimer                        =   4,
      Cmd_getPosition                          =   5,
      Cmd_setPosition                          =   6,
      Cmd_orbitCamera                          =   7,
      Cmd_playerFocusCamera                    =   8,
      Cmd_focusCamera                          =   9,
      Cmd_smoothCameraPath                     =  10,
      Cmd_warpObject                           =  11,
      // 12   (no name registered; jump-table entry -> the shared exit)
      Cmd_tagGetString                         =  13,
      Cmd_forceFrameRender                     =  14,
      Cmd_newNavigation                        =  15,
      Cmd_showMem                              =  16,
      Cmd_purgeDebris                          =  17,
      Cmd_damage                               =  18,
      Cmd_damageDetail                         =  19,
      Cmd_dropPod                              =  20,
      Cmd_setDropPodParams                     =  21,
      Cmd_snow                                 =  22,
      // 23   (no name registered; jump-table entry -> the shared exit)
      Cmd_cycleCamera                          =  24,
      Cmd_createServer                         =  25,
      Cmd_CheckForDups                         =  26,
      Cmd_loadExplosionTables                  =  27,
      Cmd_players                              =  28,
      Cmd_GoFullWhenBoth640x480                =  29,
      Cmd_GoToShellRes                         =  30,
      Cmd_GoToSimRes                           =  31,
      Cmd_ForceToShellRes                      =  32,
      Cmd_record                               =  33,
      Cmd_fadeEvent                            =  34,
      Cmd_ffEvent                              =  35,
      Cmd_editWG                               =  36,
      Cmd_notifyMissionEnd                     =  37,
      Cmd_missionEndConditionMet               =  38,
      Cmd_toggleFPS                            =  39,
      Cmd_getKills                             =  40,
      Cmd_getDeaths                            =  41,
      Cmd_getPing                              =  42,
      Cmd_getName                              =  43,
      Cmd_getMarkerName                        =  44,
      Cmd_getObjectName                        =  45,
      Cmd_getObjectId                          =  46,
      Cmd_getSquad                             =  47,
      Cmd_getTeam                              =  48,
      Cmd_getTeamNameFromTeamId                =  49,
      Cmd_getTeamColorFromBits                 =  50,
      Cmd_getTeamBitsFromColor                 =  51,
      Cmd_setTeam                              =  52,
      Cmd_getTeamAvgPing                       =  53,
      Cmd_getTeamKills                         =  54,
      Cmd_getTeamDeaths                        =  55,
      Cmd_getVehicleHUDName                    =  56,
      Cmd_getHUDName                           =  57,
      Cmd_isShutdown                           =  58,
      Cmd_isCloaked                            =  59,
      Cmd_getDistance                          =  60,
      Cmd_getGroupDistance                     =  61,
      Cmd_randomInt                            =  62,
      Cmd_randomfloat                          =  63,
      Cmd_healObject                           =  64,
      Cmd_damageObject                         =  65,
      Cmd_damageArea                           =  66,
      Cmd_reloadObject                         =  67,
      Cmd_playSound                            =  68,
      Cmd_playVoice                            =  69,
      Cmd_serverInitScoreBoard                 =  70,
      Cmd_messageBox                           =  71,
      Cmd_localMessageBox                      =  72,
      Cmd_serverResetScores                    =  73,
      Cmd_isSafe                               =  74,
      Cmd_GetLeader                            =  75,
      Cmd_setNavMarker                         =  76,
      Cmd_PlayerDropNavMarker                  =  77,
      Cmd_getConnectedClient                   =  78,
      Cmd_ban                                  =  79,
      Cmd_PM_getPlayerCount                    =  80,
      Cmd_PM_getPlayer                         =  81,
      Cmd_PM_getPlayerNum                      =  82,
      Cmd_PM_vehicleIdToPlayerNum              =  83,
      Cmd_PM_playerNumToVehicleId              =  84,
      Cmd_getConnection                        =  85,
      Cmd_fileWrite                            =  86,
      Cmd_getDate                              =  87,
      Cmd_getTime                              =  88,
      Cmd_getCurrentTime                       =  89,
      Cmd_setHostile                           =  90,
      Cmd_listHostilities                      =  91,
      Cmd_flushConsoleScheduler                =  92,
      Cmd_getFancyDeathMessage                 =  93,
      Cmd_showVersion                          =  94,
      Cmd_strlen                               =  95,
      Cmd_strAlign                             =  96,
      Cmd_TRMissionObjStatus                   =  97,
      Cmd_missionObjStatus                     =  98,
      Cmd_loadSinglePlayMission                =  99,
      Cmd_setHudTimer                          = 100,
      Cmd_playAnimSequence                     = 101,
      Cmd_stopAnimSequence                     = 102,
      Cmd_setAnimSequence                      = 103,
      Cmd_isGroupDestroyed                     = 104,
      Cmd_objectsWithinRadius                  = 105,
      Cmd_addSquadOrder                        = 106,
      Cmd_removeSquadOrder                     = 107,
      Cmd_addGeneralOrder                      = 108,
      Cmd_removeGeneralOrder                   = 109,
      Cmd_TRForceToDebrief                     = 110,
      Cmd_forceToDebrief                       = 111,
      Cmd_SquadVictoryYell                     = 112,
      Cmd_squawkEnabled                        = 113,
      Cmd_squawkChatEnabled                    = 114,
      Cmd_clientCursorOn                       = 115,
      Cmd_clientCursorOff                      = 116,
      Cmd_setHudMapViewOffset                  = 117,
      Cmd_setGameInfo                          = 118,
      Cmd_Pick                                 = 119,
      Cmd_PickVehicle                          = 120,
      Cmd_PickStaticShape                      = 121,
      Cmd_joinServer                           = 122,
      Cmd_copyVolToDisk                        = 123,
      Cmd_flushVolFromDisk                     = 124,
      Cmd_loadMissionSoundVolume               = 125,
      Cmd_cdAudioNew                           = 126,
      Cmd_cdAudioCycle                         = 127,
      Cmd_cdAudioStop                          = 128,
      Cmd_cdAudioFadeStop                      = 129,
      Cmd_cdAudioStoponEndCurTrack             = 130,
      Cmd_cdAudioGetVolume                     = 131,
      Cmd_registerCdAudioTrack                 = 132,
      Cmd_preLoad                              = 133,
      Cmd_preLoadFile                          = 134,
      Cmd_preLoadMaterialList                  = 135,
      Cmd_preLoadDTS                           = 136,
      Cmd_PreLoadExplosionTables               = 137,
      Cmd_PreLoadEcho                          = 138,
      Cmd_roundingErrorTest                    = 139,
      Cmd_FPU_showCW                           = 140,
      Cmd_FPU_setCW                            = 141,
      Cmd_isMultiplayer                        = 142,
      Cmd_setStaticShapeShortName              = 143,
      Cmd_setStaticShapeLongName               = 144,
      Cmd_lockUserInput                        = 145,
      Cmd_getVehicleNavMarkerLocation          = 146,
      Cmd_getVehicleNavMarkerId                = 147,
      Cmd_dist                                 = 148,
      Cmd_stopPlayerVehicle                    = 149,
      Cmd_setWidescreen                        = 150,
      Cmd_setHudLabel                          = 151,
      Cmd_heapCheck                            = 152,
      Cmd_resetLastHitBy                       = 153,
      Cmd_getCurrentTargetID                   = 154,
      Cmd_getShieldDirStr                      = 155,
      Cmd_flushDustManager                     = 156,
      Cmd_getCDRomDrive                        = 157,
      Cmd_checkForFile                         = 158,
      Cmd_checkDirectXVersion                  = 159,
      Cmd_checkDisk                            = 160,
      Cmd_getWindowTitle                       = 161,
      Cmd_getNavMarkerStatus                   = 162,
      Cmd_setHudChatDisplayType                = 163,
      Cmd_regOk                                = 164,
      Cmd_regEqual                             = 165,
      Cmd_checkDiskFreeSpace                   = 166,
      Cmd_createSSMutex                        = 167
   };

   ESBasePlugin();
   const char *consoleCallback( CMDConsole *console, int id, int argc, const char *argv[] );
   void init();
   void startFrame();
   void endFrame();
};

#endif // _SSSERVERCONSOLEPLUGIN_H_
