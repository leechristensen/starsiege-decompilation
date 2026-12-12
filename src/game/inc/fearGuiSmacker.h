//------------------------------------------------------------------------------
// Description 
//    
// $Workfile$
// $Revision$
// $Author  $
// $Modtime $
//
//------------------------------------------------------------------------------

#ifndef _GUISMACKER_H_
#define _GUISMACKER_H_

#include "simGuiActiveCtrl.h"
#include "chunkedBitmap.h"
#include "inspect.h"
#include "timer.h"
#include "smack.h"

//--------------------------------------
namespace SimGui
{

class SmackerCtrl : public SimGui::ActiveCtrl
{
private:
   typedef SimGui::ActiveCtrl Parent;

protected:
   static int smackerCtrlVersion;

   //--------------------------------------
   // Smacker dll instance stuff
   static HMODULE hSmacker;
   static int  smackerInstanceCount;

   typedef Smack PTR4* (RADEXPLINK *FN_SmackOpen)(const char PTR4* name,u32 flags,u32 extrabuf);
   typedef void (RADEXPLINK *FN_SmackClose)(Smack PTR4* smk);
   typedef u32  (RADEXPLINK *FN_SmackDoFrame)(Smack PTR4* smk);
   typedef void (RADEXPLINK *FN_SmackNextFrame)(Smack PTR4* smk);
   typedef void (RADEXPLINK *FN_SmackToBuffer)(Smack PTR4* smk,u32 left,u32 top,u32 Pitch,u32 destheight,const void PTR4* buf,u32 Flags);
   typedef u32  (RADEXPLINK *FN_SmackSoundOnOff)(Smack PTR4* smk,u32 on);
   typedef u32  (RADEXPLINK *FN_SmackWait)(Smack PTR4* smk);
   typedef u32  (RADEXPLINK *FN_SmackUseMMX)(u32 flag); 
   typedef void (RADEXPLINK *FN_SmackColorTrans)(Smack PTR4* smk,const void PTR4* trans);
   typedef u8   (RADEXPLINK *FN_SmackSoundUseDirectSound)(void PTR4* dd); 
   typedef void (RADEXPLINK *FN_SmackVolumePan)(Smack PTR4* smk, u32 trackflag,u32 volume,u32 pan);
   typedef void (RADEXPLINK *FN_SmackGoto)(Smack PTR4* smk, u32 frame);
   typedef void (RADEXPLINK *FN_SmackSimulate)(u32 simspeed);

   static FN_SmackOpen       SmackOpen;
   static FN_SmackClose      SmackClose;
   static FN_SmackDoFrame    SmackDoFrame;
   static FN_SmackNextFrame  SmackNextFrame;
   static FN_SmackToBuffer   SmackToBuffer;
   static FN_SmackSoundOnOff SmackSoundOnOff;
   static FN_SmackWait       SmackWait;
   static FN_SmackUseMMX     SmackUseMMX;
   static FN_SmackColorTrans SmackColorTrans;
   static FN_SmackSoundUseDirectSound SmackSoundUseDirectSound;
   static FN_SmackVolumePan  SmackVolumePan;
   static FN_SmackGoto       SmackGoto;
   static FN_SmackSimulate   SmackSimulate;

   GFXBitmap *bmp;
   ChunkedBitmap cBmp;
   char remap[256];

   Smack *smk;
   int smkTag;
   bool loop;
   DWORD movieDoneTag;
   bool preload;
   bool stretch;
   int  palStart;
   int  palColors;
   bool paused;
   bool finished;
   float volume;

   void openSmacker();
   void closeSmacker();

   void update(GFXSurface *sfc);
   void translate();
   
   bool onSimMessageEvent(const SimMessageEvent *);
      
public:
   SmackerCtrl();

   virtual bool onAdd();
   virtual void onRemove();

   void open(int tag);
   void open(const char *name);
   void close();
   void pause(bool tf) {paused = tf;}
   bool isPaused() {return paused;}

   void setStretch(bool tf) {stretch = tf;}
   void setMovieDoneTag(DWORD newTag) {movieDoneTag = newTag;}

   void onClose();
   void onPreRender();
   void onRender(GFXSurface *sfc, Point2I offset, const Box2I &);
   bool isPlaying();
   
   bool processEvent(const SimEvent *event);

   void inspectRead(Inspect *insp);
   void inspectWrite(Inspect *insp);

   DECLARE_PERSISTENT(SmackerCtrl);
   Persistent::Base::Error write( StreamIO &sio, int, int );
   Persistent::Base::Error read( StreamIO &sio, int, int );
   int version() {return smackerCtrlVersion;}
};   


inline bool SmackerCtrl::isPlaying()
{
   return (!finished);
}   

};

#endif //_GUISMACKER_H_
