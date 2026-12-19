//------------------------------------------------------------------------------
// Description 
//    
// $Workfile$
// $Revision$
// $Author  $
// $Modtime $
//
//------------------------------------------------------------------------------

#ifndef _GOGLTX_H_
#define _GOGLTX_H_

//Includes
#include <windows.h>
#include <gl/gl.h>
#include <base.h>
#include "g_types.h"
#include "gOGLSfc.h"

#ifdef __BORLANDC__
#pragma option -a4
#endif
#ifdef _MSC_VER
#pragma pack(push,4)
#endif

/* SGIS_multitexture -- the extension Starsiege.exe actually uses */
#ifndef GL_TEXTURE0_SGIS
#define GL_TEXTURE0_SGIS                    0x835E
#define GL_TEXTURE1_SGIS                    0x835F
#endif




class  GFXBitmap;
struct GFXBitmap::CacheInfo;
struct GFXLightMap;
class  GFXPalette;

namespace OpenGL {


//------------------------------------------------------------------------------
//-------------------------------------- TextureCache
//
class Surface::TextureCache
{

   static char const* const sm_pMultiTextureExtStringARB;
   static char const* const sm_pMultiTextureExtStringSGI;
   static char const* const sm_pPackedPixelsExtString;
   // 1.000: paletted texture extensions (the two member names are guesses)
   static char const* const sm_pPalettedTextureExtString;
   static char const* const sm_pSharedPaletteExtString;

   static UInt32 sm_cacheMagic;

   // Extension function structures.
   //
  public:
   // Restored from Starsiege.exe: the original OpenGL::Surface::TextureCache carries this
   // struct and this revision of the source has it commented out, which makes every member
   // after it sit 12 bytes low.
   struct {
      void (__stdcall* glMTexCoord2fv) (GLenum, GLfloat*);
      void (__stdcall* glMTexCoord4fv) (GLenum, GLfloat*);
      void (__stdcall* glSelectTexture)(GLenum);
   } m_multiTexExtSGI;

   // 1.004 drops SGIS_multitexture and binds ARB_multitexture here (rbgfx.lib's records name
   // the third pointer glActiveTexture).
   struct {
      void (__stdcall* glMTexCoord2fv) (GLenum, GLfloat*);
      void (__stdcall* glMTexCoord4fv) (GLenum, GLfloat*);
      void (__stdcall* glSelectTexture)(GLenum);
   } m_multiTexExtARB;

   // 1.000: one proc pointer at 0x18, fetched as "glColorTableEXT" in determineExtensions
   // (the member's name is a guess)
   void (__stdcall* m_glColorTableEXT)(GLenum, GLenum, GLsizei, GLenum, GLenum, const GLvoid*);

   bool m_supportsPackedPixels;

   enum GeneralState {
      Disabled = 0,
      Enabled,
      Undetermined
   };
  
  private:
   void dumpOGLTextureNormal(const GFXBitmap*, const bool clamp);
   void dumpOGLTextureAlpha(const GFXBitmap*, const bool clamp);
   void dumpOGLTextureTransparent(const GFXBitmap*, const bool clamp);
   void dumpOGLLightmap(GFXLightMap*);

   void refreshOGLTextureNormal(const GFXBitmap*, const bool clamp);
   void refreshOGLTextureAlpha(const GFXBitmap*, const bool clamp);
   void refreshOGLTextureTransparent(const GFXBitmap*, const bool clamp);

   void dumpOGLTexturePacked(const GFXBitmap*, bool transparent, const bool clamp);
   void refreshOGLTexturePacked(const GFXBitmap*, bool transparent, const bool clamp);
   void dumpOGLLightmapPacked(GFXLightMap*);
   // 1.000: paletted textures (GL_EXT_paletted_texture); the names are guesses
   void dumpOGLTexturePaletted(const GFXBitmap*, bool transparent, const bool clamp);
   void refreshOGLTexturePaletted(const GFXBitmap*, const bool clamp);

   bool isFromCurrentRound(const GFXBitmap::CacheInfo&) const;
   bool isFromCurrentRoundLM(const GFXBitmap::CacheInfo&) const;
   bool isCurrentDynamic(const GFXBitmap::CacheInfo& in_rCI) const;
   GLuint getTexName(const GFXBitmap::CacheInfo& in_rCI) const;

   GLuint chooseDynamicName(GFXBitmap::CacheInfo& in_rCacheInfo);     // 1.000: one cache, no arena

  public:
   void touchEntryIfNecessary(GFXBitmap::CacheInfo& in_rCacheInfo);

  protected:
   static UInt32 sm_currFlushNum;

   UInt32        m_currFrameKey;

   GeneralState m_texUnitState[2];
   GLenum       m_texUnitMode[2];
   GLenum       m_srcBlend;
   GLenum       m_dstBlend;
   GeneralState m_transpEnabled;
   GeneralState m_zTestEnabled;
   GeneralState m_zWriteEnabled;
   GLenum       m_zMode;
   GeneralState m_fogEnabled;

   int          m_currentTexUnit;
   int          m_currentTexName[2];
   void setTexUnit(int u);

   UInt8*       m_pTranslationBuffer;

   typedef Vector<GLuint> TextureNameVector;
   TextureNameVector m_currNormalNames;

   struct DynamicCacheEntry {
      DynamicCacheEntry* pPrev;
      DynamicCacheEntry* pNext;


      UInt32             wrapNumber;
      GLuint             texName;
   };

   typedef Vector<DynamicCacheEntry> DCEntryVector;
   
   // 1.000 has one cache of 0x1000 entries, not six arenas by size: one vector at 0x70 linked to
   // three single sentries (0x80, 0x90, 0xa0).  The singular names are guesses.
   static const UInt32 csm_numDynamicEntries;

   DCEntryVector     m_dynamicEntries;

   DynamicCacheEntry m_freeListSentry;
   DynamicCacheEntry m_inuseSentryHead;
   DynamicCacheEntry m_inuseSentryTail;
   
   void refreshOGLTexture(const GFXBitmap*);

   DynamicCacheEntry* getCacheEntry(const GFXBitmap::CacheInfo& in_rCI);

   //-------------------------------------- Palette elements
  public:
   void setPalette(GFXPalette* in_pPalette);
   void setGamma(const float in_gamma);

   struct MPCacher {
      GLubyte data[256*4];
      GLubyte dataTransparent[256*4];
      GLushort dataPacked[256];
      GLushort dataPackedTransparent[256];
      GLenum  packedType;
      GLenum  packedTransparentType;
      Int32   paletteIndex;
   };

   float       m_gamma;

  private:
   GFXPalette* m_pPalette;

   MPCacher m_multiPalettes[16];

   MPCacher* getMPCache(const Int32 in_palIndex);

   void determineExtensions();

   Surface* m_pSurface;
  public:
   TextureCache(Surface*);
   ~TextureCache();

   bool supportsSGIMultiTexture() const { return m_multiTexExtSGI.glMTexCoord2fv != NULL; }
   bool supportsARBMultiTexture() const { return m_multiTexExtARB.glMTexCoord2fv != NULL; }
   bool supportsPackedPixels()    const { return m_supportsPackedPixels;                  }
   bool supportsPalettedTextures() const { return m_glColorTableEXT != NULL;              }

   void invalidateCurrTexState(UInt32);

   void cacheBitmap(const GFXBitmap*      in_pBitmap,
                    GFXBitmap::CacheInfo& in_rCacheInfo,
                    int                   in_texUnit,
                    const bool            in_clampMode);
   void refreshBitmap(const GFXBitmap*      in_pBitmap,
                      GFXBitmap::CacheInfo& in_rCacheInfo);
   bool setTexture(GFXBitmap::CacheInfo& in_rCacheInfo, int in_texUnit = 0);


   bool isCurrent(GFXBitmap::CacheInfo& in_rCacheInfo);
   bool isCurrentLM(GFXBitmap::CacheInfo& in_rCacheInfo);

   // For lightmaps
   //
   bool setLightmap(GFXBitmap::CacheInfo& in_rCacheInfo, int in_texUnit = 0);
   void cacheLightmap(GFXLightMap*          io_pLightmap,
                      GFXBitmap::CacheInfo& in_rCacheInfo,
                      int                   in_texUnit);

   void flushLightMap(GFXBitmap::CacheInfo& in_rCacheInfo);

   void enableTexUnits(const bool in_texUnit0,
                       const bool in_texUnit1 = false);
   void setTexMode(const GLenum in_mode0,
                   const GLenum in_mode1 = GL_REPLACE);
   void setBlendMode(const GLenum in_srcFactor,
                     const GLenum in_dstFactor);
   void setTransparent(const bool in_transp);
   void enableZBuffering(const bool   in_enableTest,
                         const bool   in_enableWrite,
                         const GLenum in_compare);
   void enableFog(const bool in_enable);

   void flushCache();
   void clearState();   

   void incFrameKey() { m_currFrameKey++; }

   // querys
  public:
   bool isTexturing() const { return m_texUnitState[0] == Enabled; }
};


//------------------------------------------------------------------------------
//-------------------------------------- HandleCache
//
struct HandleCacheEntry
{
   enum HandleFlags { LightMapValid = 1 };

   GFXTextureHandle  handle;
   UInt32            flags;
   HandleCacheEntry* hashLink;
   HandleCacheEntry* next;
   HandleCacheEntry* prev;

   Point2F coordScale, coordTrans;

   Point2F m_col0;
   Point2F m_col1;
   Point2F m_col2;

   bool isTerrain;
   UInt32 frameKey;

   const GFXBitmap* pBmp;
   GFXLightMap*     pLMap;
   int              size;
   GFXCacheCallback cb; // if it has one of these, we have to regen
                        // the bitmap when it's recached.

   GFXBitmap::CacheInfo  bitmapCacheInfo;
   GFXBitmap::CacheInfo* pLightmapCacheInfo;

   HandleCacheEntry();
   ~HandleCacheEntry();
};

class HandleCache
{
  private:
   int                  m_entryTableSize;
   int                  m_numHandles;
   HandleCacheEntry*    m_currentEntry;
   HandleCacheEntry**   m_entryTable;

   HandleCacheEntry     m_freeListTail;
   HandleCacheEntry     m_freeListHead;

   HandleCacheEntry*    m_array;

   void touch(HandleCacheEntry *entry);
   UInt32 HashHandle(GFXTextureHandle);
   Bool HandleEqual(const GFXTextureHandle&, const GFXTextureHandle&);

  public:
   HandleCache(int numHandles, int handleTableSize);
   ~HandleCache();

   void  HashInsert(HandleCacheEntry *);

   HandleCacheEntry* getFreeEntry(Surface::TextureCache*);
   HandleCacheEntry* getCurrentEntry() { return m_currentEntry; }

   GFXLightMap* getLightMap();
   void setLightMap(int lightScale, GFXLightMap *map);
   void setTextureMap(const GFXBitmap *bmp);
   void setMipLevel(int mipLevel);
   Bool setTextureHandle(GFXTextureHandle tex);
   void flush();
};

//------------------------------------------------------------------------------
//-------------------------------------- Public inlines
//
inline void
Surface::TextureCache::setBlendMode(const GLenum in_srcFactor,
                                    const GLenum in_dstFactor)
{
   if (in_srcFactor != m_srcBlend ||
       in_dstFactor != m_dstBlend) {
      glBlendFunc(in_srcFactor, in_dstFactor);
   }

   m_srcBlend = in_srcFactor;
   m_dstBlend = in_dstFactor;
}

inline void
Surface::TextureCache::setTransparent(const bool in_transp)
{
   GeneralState desired = in_transp ? Enabled : Disabled;

   if (desired != m_transpEnabled) {
      if (in_transp == true) {
         glEnable(GL_ALPHA_TEST);
         glAlphaFunc(GL_GREATER, GLclampf(0.65));
      } else {
         glDisable(GL_ALPHA_TEST);
      }
   }
   m_transpEnabled = desired;
}

inline void
Surface::TextureCache::enableFog(const bool in_enable)
{
   GeneralState desired = in_enable ? Enabled : Disabled;
   if (m_fogEnabled != desired) {
      m_fogEnabled = desired;

      if (in_enable)
         glEnable(GL_FOG);
      else
         glDisable(GL_FOG);
   }
}


inline void
Surface::TextureCache::enableZBuffering(const bool   in_enableTest,
                                        const bool   in_enableWrite,
                                        const GLenum in_compare)
{
   GeneralState desiredTest  = in_enableTest  ? Enabled : Disabled;
   GeneralState desiredWrite = in_enableWrite ? Enabled : Disabled;

   if (desiredTest != m_zTestEnabled) {
      if (in_enableTest)
         glEnable(GL_DEPTH_TEST);
      else
         glDisable(GL_DEPTH_TEST);
      m_zTestEnabled = desiredTest;
   }

   if (desiredWrite != m_zWriteEnabled) {
      if (in_enableWrite)
         glDepthMask(GL_TRUE);
      else
         glDepthMask(GL_FALSE);
      m_zWriteEnabled = desiredWrite;
   }


   if (in_compare != m_zMode) {
      glDepthFunc(in_compare);
      m_zMode = in_compare;
   }
}

inline void
Surface::TextureCache::clearState()
{
   m_texUnitState[0]    = Undetermined;
   m_texUnitState[1]    = Undetermined;
   m_texUnitMode[0]     = -1;
   m_texUnitMode[1]     = -1;
   m_srcBlend           = -1;
   m_dstBlend           = -1;
   m_transpEnabled      = Undetermined;
   m_zTestEnabled       = Undetermined;
   m_zWriteEnabled      = Undetermined;
   m_zMode              = -1;
   m_fogEnabled         = Undetermined;

   m_currentTexUnit    = -2;
   m_currentTexName[0] = -1;
   m_currentTexName[1] = -1;
}

inline void
Surface::TextureCache::setTexUnit(int u)
{
   // The original inline carries a constant local that emits no code: setTexMode and
   // enableTexUnits only match with it.  Its name and its use in the assert are a guess.
   const int maxTexUnit = 1;
   AssertFatal(u == 0 || (supportsSGIMultiTexture() && u == maxTexUnit), "oob tex unit");

   // Original shape: the unit is tested first and the extension second, which is why the inlined
   // copies in setTexMode read `if (u != m_currentTexUnit) { ...; if (supports...) select; }`.
   if (u != m_currentTexUnit) {
      m_currentTexUnit = u;

      if (supportsSGIMultiTexture())
         m_multiTexExtSGI.glSelectTexture(u == 0 ? GL_TEXTURE0_SGIS : GL_TEXTURE1_SGIS);
   }
}

inline Surface::TextureCache::MPCacher*
Surface::TextureCache::getMPCache(const Int32 in_palIndex)
{
   if (m_multiPalettes[0].paletteIndex  == in_palIndex) return &m_multiPalettes[0];
   if (m_multiPalettes[1].paletteIndex  == in_palIndex) return &m_multiPalettes[1];
   if (m_multiPalettes[2].paletteIndex  == in_palIndex) return &m_multiPalettes[2];
   if (m_multiPalettes[3].paletteIndex  == in_palIndex) return &m_multiPalettes[3];
   if (m_multiPalettes[4].paletteIndex  == in_palIndex) return &m_multiPalettes[4];
   if (m_multiPalettes[5].paletteIndex  == in_palIndex) return &m_multiPalettes[5];
   if (m_multiPalettes[6].paletteIndex  == in_palIndex) return &m_multiPalettes[6];
   if (m_multiPalettes[7].paletteIndex  == in_palIndex) return &m_multiPalettes[7];
   if (m_multiPalettes[8].paletteIndex  == in_palIndex) return &m_multiPalettes[8];
   if (m_multiPalettes[9].paletteIndex  == in_palIndex) return &m_multiPalettes[9];
   if (m_multiPalettes[10].paletteIndex == in_palIndex) return &m_multiPalettes[10];
   if (m_multiPalettes[11].paletteIndex == in_palIndex) return &m_multiPalettes[11];
   if (m_multiPalettes[12].paletteIndex == in_palIndex) return &m_multiPalettes[12];
   if (m_multiPalettes[13].paletteIndex == in_palIndex) return &m_multiPalettes[13];
   if (m_multiPalettes[14].paletteIndex == in_palIndex) return &m_multiPalettes[14];
   if (m_multiPalettes[15].paletteIndex == in_palIndex) return &m_multiPalettes[15];

   return &m_multiPalettes[0];
}

} // namespace OpenGL

#ifdef __BORLANDC__
#pragma option -a.
#endif
#ifdef _MSC_VER
#pragma pack(pop)
#endif

#endif //_GOGLTX_H_
