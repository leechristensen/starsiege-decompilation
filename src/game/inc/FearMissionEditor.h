#include "sim.h"
#include "sim3Dev.h"
#include "simaction.h"
#include "siminput.h"
#include "simcanvas.h"
#include "simRenderGrp.h"
#include "simGuiCanvas.h"
#include "simSetIterator.h"
#include "simGuiTSCtrl.h"
#include "g_surfac.h"
#include "g_bitmap.h"
#include "ts_camera.h"
#include "m_mul.h"
#include "simContainer.h"
#include "simGame.h"
#include "netPacketStream.h"
#include "netGhostManager.h"
#include "missionObjectList.h"

#ifndef _INC_FEARMISSIONEDITOR
#define _INC_FEARMISSIONEDITOR

class FearMissionEditor : public SimObject
{
   friend class FearMissionPlugin;
   
   private:

      typedef SimObject Parent;
   
      //
      class SelectionSet : public SimSet
      {
         public:
         
            void           deleteSet();
            void           clearSet();
            SimObject *    addObject( SimObject * obj );
            void           removeObject( SimObject * obj );
            Point3F &      getCentroid(){ return( mCentroid ); };
            void           calcCentroid();
            bool           anyItemLocked();
            bool           objectInSet( const SimObject * obj );
            
         private:

            Point3F mCentroid;
            typedef SimSet Parent;
            
      } mSelection;

   
      // one level simple undo
   private:
      struct InfoEntry {
         int            mId;
         int            mNum;
         TMat3F         mTmat;
         SimManager *   mManager;
      };
      Vector< InfoEntry > mUndoInfo;
      
   public:

      void saveInfo( SimObject * obj, bool allowRecurse = true );
      void restoreInfo();
      
   private:
   
      // intercepts on the plane from the origin
      Point3F           mPlaneXYIntercept;
      Point3F           mPlaneXYOffset;
      float             mPlaneZIntercept;
      float             mPlaneZOffset;
      DWORD             mLastTime;
      float             mRotationSnap;
      EulerF            mRotSum;
      Point3F           mGranularity;
      Point2I           mLastMousePos;
      
      //
      class RenderImage : public SimRenderImage
      {
         public:
         
            RenderImage(){ itype = SimRenderImage::Overlay; }
            void render( TSRenderContext &rc);

            SimManager *         mManager;
            FearMissionEditor *  mME;
            
      } mRenderImage;

   public:
   
      //
      class TypeInfo
      {
         public:
            
            TypeInfo();
            ~TypeInfo();
            
            char *               mClassName;
            DWORD                mPlaceMask;

            Resource<GFXBitmap>  mSelectedBmp;
            Resource<GFXBitmap>  mUnselectedBmp;
      };

      bool addTypeInfo( const char * name, int mask, const char * selBmpName = NULL, const char * unselBmpName = NULL );
      bool removeTypeInfo( const char * name );
      TypeInfo * getTypeInfo( const SimObject * obj );
      TypeInfo * getTypeInfo( const char * name );
      DWORD getPlaceMask( const SimObject * obj );

      // inline      
      void     setGrabMask( DWORD mask ){ mGrabMask = mask; };
      void     setDefPlaceMask( DWORD mask ){ mDefPlaceMask = mask; };   
      bool     getTransform( SimObject * obj, TMat3F & transform );
      bool     setTransform( SimObject * obj, TMat3F & transform );
   
      Vector< TypeInfo * > mTypeInfo;
      DWORD    mGrabMask;
      DWORD    mDefPlaceMask;
      
      void loadBitmap( Resource<GFXBitmap> & hBitmap, const char * name );
      
      Resource<GFXBitmap>  mDefSelectedBmp;
      Resource<GFXBitmap>  mDefUnselectedBmp;
      Resource<GFXBitmap>  mLockSelectedBmp;
      Resource<GFXBitmap>  mLockUnselectedBmp;
      
   private:
   
      SimCollisionInfo  mGrabInfo;
      SimCollisionInfo  mPlaceInfo;
      
      // helper functions
      SimObject *    getCamera();
      
      // simObject methods   
	   bool     onAdd();
	   void     onRemove();
      void     onDeleteNotify(SimObject * obj);
      bool     processEvent( const SimEvent * event );
      bool     processQuery( SimQuery * query );
   
      // events
      bool     onSim3DMouseEvent( const Sim3DMouseEvent * event );
      bool     onSimEditEvent( const SimEditEvent * event );
      bool     onSimGainFocusEvent( const SimGainFocusEvent * event );
      bool     onSimLoseFocusEvent( const SimLoseFocusEvent * event );
      bool     onSimInputPriorityQuery( SimInputPriorityQuery * query );
      bool     onSimRenderQueryImage( SimRenderQueryImage * query );

      bool     getLOSIntercept( const Sim3DMouseEvent * event, 
         SimCollisionInfo * info, DWORD allowedTypes, int objId = -1 );
      bool getPlaneIntercepts( const Sim3DMouseEvent * event );

      // allow one level of recursion to adjust the selection set..
      bool getDropTarget(int dropType, Point3F & target);
      void dropObjectDown( SimObject * obj, bool allowRecurse = true );
      void moveObjectRelative( SimObject * obj, Point3F & delta, bool allowRecurse = true );
      void moveObjectAbsolute( SimObject * obj, Point3F & pos, bool allowRecurse = true );
      void rotateObject( SimObject * obj, Point3F & anchor, EulerF & rot, bool allowRecurse = true );
      void onDrop( SimObject * obj, int dropType, bool allowRecurse = true );
      
      SimObject * getObject( UINT objID );

      void getConsoleOptions();
      void getSystemKeys();
      
      // edit stuff
      void copySelection();
      void pasteFile(const char * pasteFile, bool toCopyPosition = false);
      void pasteSelection();
      void deleteSelection();
      void dropSelection();
      
      enum {
         DropAtCamera,
         DropWithRotAtCamera,
         DropBelowCamera,
         DropToScreenCenter,
         DropToSelectedObject,
         DropToCopyPosition,
      };
      
      enum {
         RotateXAxis,
         RotateYAxis,
         RotateZAxis,
      };
      
      enum {
         InputFocus              =     BIT(0),
         Enabled                 =     BIT(1),
         RenderHandles           =     BIT(2),
         LeftMouseDrag           =     BIT(3),
         SnapToGrid              =     BIT(5),
         ConstrainXAxis          =     BIT(6),
         ConstrainYAxis          =     BIT(7),
         ConstrainZAxis          =     BIT(8),
         SnapRotations           =     BIT(9),
         DropToGround            =     BIT(10),
         ShowEditObjects         =     BIT(11),
         UsePlaneMovement        =     BIT(12),
         Mod1                    =     BIT(13),
         Mod2                    =     BIT(14),
         Mod3                    =     BIT(15),
      };

      Point3F           copyPosition;
      BitSet32          mFlags;   
      int               mDropType;
      int               mRotateAxis;
      SimManager *      mTargetManager;
      SimGui::Canvas *  mCanvas;
      
      // camera bookmark stuff..
   private:
      TMat3F mBookmarkPos[10];
      
   public:
      void placeBookmark( int index );
      void gotoBookmark( int index );
      
      // begin - cursor stuff
      enum {
         HandCursor = 0,
         LockCursor,
         RotateCursor,
         MoveCursor,
         ArrowCursor,
         GrabHand,
      };
      
      struct CursorInfo
      {
         Resource<GFXBitmap>  mBmp;
         Point2I              mHotspot;
         int                  mCursorId;
      };
      Vector< CursorInfo * >    mCursors;
         
      void loadCursor( const int cursorId, const char * name, Point2I & hotspot );
      void setCursor( const int cursorId );
      
      // end - cursor stuff
      
      FearMissionEditor();
      ~FearMissionEditor();
      bool init();
      void lockManager();
      void unlockManager();      

      SimObject * addObject( SimObject * obj );
      SimGroup * getAddGroup();
      
      int getWorldId( SimObject * obj );
      
      // inline functions
      void setManager( SimManager * sm ){ mTargetManager = sm; };
      SimManager * getManager(){ return( mTargetManager ); };
      void setCanvas( SimGui::Canvas * sc ){ mCanvas = sc; };
      SimGui::Canvas * getCanvas(){ return( mCanvas ); };

      void rebuildCommandMap();
};

#endif