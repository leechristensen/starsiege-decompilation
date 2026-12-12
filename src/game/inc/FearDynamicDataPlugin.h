//----------------------------------------------------------------------------
// Description:   Original dynamic data plugin
//
// $Workfile$     FearDynamicDataPlugin.h
// $Revision$     1.0
// $Author  $     Robert Mobbs (robertm@dynamix.com)
// $Modtime $     04/11/98
//
// Copyright (c) 1998 Dynamix Incorporated.  All rights reserved
//----------------------------------------------------------------------------

#ifndef _H_DYNAMICDATAPLUGIN
#define _H_DYNAMICDATAPLUGIN

#include <simconsoleplugin.h>
#include "persist.h"
#include <dynamicDataBlockClass.h>

#if defined(__BORLANDC__) && (__BORLANDC__ < 0x0530)
typedef typeinfo type_info;
#endif

class StreamIO;
class FileRStream;
class FileWStream;
class SimObject;
#include <ssCampaignDataBlockRegistry.h>

enum
{
   DynDataWriteObject = 0, DynDataReadObject = 1,
   DynDataWriteClassType = 2, DynDataReadClassType = 3,
   ScanXLoad = 4, ScanXWrite = 5, ScanXFlush = 6, ScanXEcho = 7,
   EncyclopediaLoad = 8, EncyclopediaWrite = 9,
   EncyclopediaFlush = 10, EncyclopediaEcho = 11,
   MissionBriefLoad = 12, MissionBriefFlush = 13, MissionBriefEcho = 14,
   CampaignLoad = 16, CampaignEcho = 17, GameLoad = 18, GameSave = 19,
   GameSetSquadMate = 20, GameSetVehicle = 21, FlushPilots = 22
};

class DynamicDataPlugin : public SimConsolePlugin, public CMDDataManager
{
   typedef SimConsolePlugin Parent;

public:
   typedef Persistent::AbstractTaggedClass::Field Field;
private:
   static DynamicDataBlockClass *classes; // original global head
   Vector<Field> tempFields;
   DynamicDataBlockClass *curClass;
   int currentFieldRank;
   static void readObjectFields( StreamIO &stream,
                                 DataBlockManager::DataBlockBase *object,
                                 bool ownStrings );

public:
   void declareDataBlock(StringTableEntry className, StringTableEntry objectName);
   const char *getDataField(StringTableEntry objectName, StringTableEntry slotName, const char *array1);
   void setDataField(StringTableEntry objectName, StringTableEntry slotName, const char *array1, int argc, const char **argv);
   static bool readDetachedClassRecords(
      StreamIO &stream, Vector<DataBlockManager::DataBlockBase *> &records );

	DynamicDataPlugin();
	~DynamicDataPlugin();

	void init();
   const char *consoleCallback( CMDConsole *, int id, int argc, const char *argv[] );
protected:
   void registerClassBegin(const char *className, const char *superclass, int dbmType);
   void registerClassEnd();
   void registerData(const char *fieldName, int type,int offset,int count=1);
   void writeObjectByName( FileWStream &stream, const char *name );
   void readObjectByName( FileRStream &stream, const char *name );
   void writeClassType( FileWStream &stream, int type );
   void readClassType( FileRStream &stream );
};


#endif // _H_DYNAMICDATAPLUGIN

