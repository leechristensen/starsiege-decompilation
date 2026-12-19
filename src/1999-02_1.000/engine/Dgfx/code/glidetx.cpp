#include <stdlib.h>
#include "fn_all.h"
#include "g_pal.h"
#include "g_bitmap.h"
#include "p_txcach.h"

#define __MSC__
#define DYNAHEADER
#include "glide.h"
#include "glidetx.h"
#include "gfxmetrics.h"
#include "g_surfac.h"

int NearestPow(int);
namespace Glide 
{

// global mip level cap... if this is set lower than 9, 
// the highest details of textures don't get downloaded and/or
// textures are subsampled on download.

extern TextureCache *tCache;
int mipCap = 9;
bool allowSubSampling = true;
//----------------------------------------------------------------------------

int CountBits(int in_val)
{
	int ret = 0;
	while(in_val)
	{
		ret++;
		in_val >>= 1;		
	}
	return ret;
}

// 1.000: the older cache (glidetx.h): the TMU work is done by TextureCache members

Bool TextureCache::setCurrentTexture(int tmuId, DWORD key, DWORD seq)
{
   curTMU = tmuId;
   curEntry = tmu[curTMU].lastEntry;
   if(curEntry) if(curEntry->key == key && curEntry->seq == seq)
   {
      changed = false;
      return true;
   }
   changed = true;
   int index = (key >> 2) % tableSize;
   curEntry = tmu[curTMU].entryTable[index];
   while(curEntry)
   {
      if(curEntry->key == key && curEntry->seq == seq)
         break;
      curEntry = curEntry->next;
   }
   if(!curEntry)
   {
      curEntry = new TextureCacheEntry;
      curEntry->key = key;
      curEntry->seq = seq;
      curEntry->next = tmu[curTMU].entryTable[index];
      tmu[curTMU].entryTable[index] = curEntry;
      tmu[curTMU].lastEntry = curEntry;
      return false;
   }
   tmu[curTMU].lastEntry = curEntry;
   return curEntry->wrapCount == tmu[curTMU].wrapCount ||
      (curEntry->wrapCount == tmu[curTMU].wrapCount - 1 &&
       curEntry->texAddress > tmu[curTMU].curTexAddress);
}


//----------------------------------------------------------------------------
void TextureCache::flushTexture(GFXBitmap *texture, GFXPalette *io_pPal, const bool in_reload)
{
   DWORD key = (DWORD) texture;
   int index = (key >> 2) % tableSize;
   TextureCacheEntry first;
   TextureCacheEntry *del;
   TextureCacheEntry *prev = tmu[0].entryTable[index];
   if(!prev)
      return;
   if(prev->key == key && prev->seq == texture->getSequenceNumber())
   {
      if(!in_reload)
      {
         tmu[0].entryTable[index] = prev->next;
         prev->next = NULL;
         if(prev == tmu[0].lastEntry)
            tmu[0].lastEntry = NULL;
         if(prev == curEntry)
         {
            changed = true;
            curEntry = NULL;
         }
         delete prev;
         return;
      }
      first.next = prev;
      prev = &first;
   }
   else
   {
      while(prev->next)
      {
         if(prev->next->key == key && prev->next->seq == texture->getSequenceNumber())
            break;
         prev = prev->next;
      }
      if(!prev->next)
         return;
   }
   if(!in_reload)
   {
      if(prev->next)
      {
         del = prev->next;
         prev->next = del->next;
         prev = del;
      }
      if(prev == tmu[0].lastEntry)
         tmu[0].lastEntry = NULL;
      if(prev == curEntry)
      {
         changed = true;
         curEntry = NULL;
      }
      delete prev;
      return;
   }
   prev = prev->next;
   if(prev->wrapCount == tmu[0].wrapCount ||
      (prev->wrapCount == tmu[0].wrapCount - 1 && prev->texAddress > tmu[0].curTexAddress))
   {
      TextureCacheEntry *saved = curEntry;
      curEntry = prev;
      GFXBitmap *bmp = (GFXBitmap *) prev->key;
      int hPow = NearestPow(bmp->height);
      int wPow = NearestPow(bmp->width);
      if(bmp->width == wPow && bmp->height == hPow && (bmp->attribute & BMA_TRANSLUCENT) == 0)
      {
         downloadData(bmp->pBits);
      }
      else if((bmp->attribute & BMA_TRANSLUCENT) == 0)
      {
         for(int j = 0; j < bmp->height; j++)
         {
            BYTE *src = bmp->pBits + bmp->stride * j;
            BYTE *dst = downloadBuffer + j * wPow;
            BYTE *dstLast = dst + bmp->width;
            while(dst < dstLast)
               *dst++ = *src++;
         }
         downloadData(downloadBuffer);
      }
      else
      {
         if(transRemapIndex != bmp->paletteIndex)
         {
            transRemapIndex = bmp->paletteIndex;
            GFXPalette::MultiPalette *mp = io_pPal->findMultiPalette(transRemapIndex);
            int i = 0;
            DWORD *t = transRemapTable;
            BYTE *pf = &mp->color[0].peFlags;
            while(i < 256)
               *t++ = (DWORD(*pf) << 8) | (pf += 4, i++);
         }
         curEntry->textureFormat = GR_TEXFMT_AP_88;
         curEntry->paletteIndex = bmp->paletteIndex;
         DWORD *destPtr = (DWORD *) downloadBuffer;
         BYTE *srcPtr = bmp->pBits;
         int j;
         for(int k = 0; k < bmp->detailLevels; k++)
         {
            int stride = bmp->stride >> (k + 1);
            int height = bmp->height >> k;
            for(j = 0; j < height; j++)
               for(int i = 0; i < stride;)
               {
                  i++;
                  *destPtr = transRemapTable[*srcPtr] |
                              (transRemapTable[*(srcPtr+1)] << 16);
                  srcPtr += 2;
                  destPtr++;
               }
         }
         downloadData(downloadBuffer);
      }
      curEntry = saved;
   }
}

//----------------------------------------------------------------------------
void TextureCache::advanceCurrentTexturePtr()
{
   DWORD size = grTexCalcMemRequired(curEntry->smallLod,
                  curEntry->largeLod, curEntry->aspectRatio,
                  curEntry->textureFormat);
   // 8-byte align size...
   size = (size + 7) & ~7;
   if(size + tmu[curTMU].curTexAddress >= tmu[curTMU].maxTexAddress)
   {
      tmu[curTMU].wrapCount += 1;
      tmu[curTMU].curTexAddress = tmu[curTMU].minTexAddress;
   }

   UInt32 low  = tmu[curTMU].curTexAddress;
   UInt32 high = tmu[curTMU].curTexAddress + size;
   low  &= ~((2 << 20) - 1);
   high &= ~((2 << 20) - 1);
   if (low != high) {
      tmu[curTMU].curTexAddress = high;

      // double check.  On banshee, this isn't always obvious...
      if(size + tmu[curTMU].curTexAddress >= tmu[curTMU].maxTexAddress) {
         tmu[curTMU].wrapCount += 1;
         tmu[curTMU].curTexAddress = tmu[curTMU].minTexAddress;
      }
   }
   curEntry->wrapCount = tmu[curTMU].wrapCount;
   curEntry->texAddress = tmu[curTMU].curTexAddress;
   tmu[curTMU].curTexAddress += size;
}

int subsamp;
int startdet;

void TextureCache::calcLodAndAspectRatio(int width, int height, int mipMapLevels)
{
	// figure out LOD and ASPECT ratio.
	int widthCount = CountBits(width);
	int heightCount = CountBits(height);

   int maxC = 0;
   subsamp = 0;
   startdet = 0;
   if(mipCap != 9)
   {
      maxC = max(widthCount - mipCap, heightCount - mipCap);
      if(maxC > 0)
      {
         maxC = min(maxC, min(widthCount -1, heightCount - 1));
         if(maxC > 0)
         {
            if(!allowSubSampling)
            {
               if(maxC > mipMapLevels - 1)
                  maxC = mipMapLevels - 1;
            }
            widthCount -= maxC;
            heightCount -= maxC;
            mipMapLevels -= maxC;
            startdet += maxC;
            if(mipMapLevels <= 0)
            {
               subsamp = 1 - mipMapLevels;
               startdet -= subsamp;
               mipMapLevels = 1;
            }
         }
      }
   }
	// ok, GR_LOD_256 = 0, GR_LOD_1 = 8
	// formula = 9 - # of highest bit in maxSize

	int bitCount = max(widthCount, heightCount);

   // don't download any mipmaps past a 1 wide/high (bitmaps include these for OGL)
   int detailLevels = min(widthCount, min(heightCount, mipMapLevels));

	curEntry->largeLod = 9 - bitCount;
	curEntry->smallLod = curEntry->largeLod + detailLevels - 1;

	// figure out the aspect ratio...
	curEntry->aspectRatio = GR_ASPECT_1x1;
	curEntry->aspectRatio += (heightCount - widthCount);
}

void TextureCache::downloadData(const void *srcPtr)
{
   GrTexInfo ti;
   ti.smallLod = curEntry->smallLod;
   ti.largeLod = curEntry->largeLod;
   ti.aspectRatio = curEntry->aspectRatio;
   ti.format = curEntry->textureFormat;
   ti.data = (void *) srcPtr;
   grTexDownloadMipMap(curTMU, curEntry->texAddress, GR_MIPMAPLEVELMASK_BOTH, &ti);
}

// 0x62a008: the remap table is filled by an indexed loop
void TextureCache::downloadTranslucentBitmap(GFXBitmap *bmp, GFXPalette *pal)
{
   if(transRemapIndex != bmp->paletteIndex)
   {
      transRemapIndex = bmp->paletteIndex;
      GFXPalette::MultiPalette *mp = pal->findMultiPalette(transRemapIndex);
      int i;   // an indexed loop, not a pointer walk
      for(i = 0; i < 256; i++)
         transRemapTable[i] = (DWORD(mp->color[i].peFlags) << 8) | i;
   }

   calcLodAndAspectRatio(bmp->width, bmp->height, bmp->detailLevels);
   curEntry->textureFormat = GR_TEXFMT_AP_88;
   curEntry->paletteIndex = bmp->paletteIndex;
   advanceCurrentTexturePtr(); // allocate memory on the card...

   int i, j, k;
   DWORD *destPtr = (DWORD *) downloadBuffer;
   if(subsamp)
   {
      const BYTE *srcPtr = bmp->pMipBits[bmp->detailLevels - 1];
      int step = 1 << subsamp;
      int shift = bmp->detailLevels - 1 + subsamp;
      int height = bmp->height >> shift;
      int stride = bmp->stride >> (shift + 1);
      int ystep = ((step << 1) * stride) * (step -1);
      for(j = 0; j < height; j++)
      {
         for(i = 0; i < stride;i++)
         {
            *destPtr++ = transRemapTable[*srcPtr] |
                         (transRemapTable[*(srcPtr + step)] << 16);
            srcPtr += step << 1;
         }
         srcPtr += ystep;
      }
   }
   else
   {
      const BYTE *srcPtr = bmp->pMipBits[startdet];
      for(k = 0; k < bmp->detailLevels; k++)
      {
         int stride = bmp->stride >> (k + 1);
         int height = bmp->height >> k;
         for(j = 0; j < height; j++)
            for(i = 0; i < stride; i++)
            {
               *destPtr++ = transRemapTable[*srcPtr] |
                           (transRemapTable[*(srcPtr+1)] << 16);
               srcPtr += 2;
            }
      }
   }
   downloadData(downloadBuffer);
}


//----------------------------------------------------------------------------
void TextureCache::downloadBitmap(GFXBitmap *bmp)
{
   calcLodAndAspectRatio(bmp->width, bmp->height, bmp->detailLevels);
   curEntry->textureFormat = GR_TEXFMT_P_8;
   curEntry->paletteIndex = bmp->paletteIndex;
   advanceCurrentTexturePtr(); // allocate memory on the card...
   if(!subsamp)
      downloadData(bmp->pMipBits[startdet]);
   else
   {
      const BYTE *srcPtr = bmp->pMipBits[startdet];
      BYTE *destPtr = downloadBuffer + 65536;

      int shift = bmp->detailLevels - 1 + subsamp;
      int height = bmp->height >> shift;
      int stride = bmp->stride >> shift;
      int xstep = 1 << subsamp;
      int ystep = (xstep * stride) * (xstep - 1);
      for(int i = 0; i < height; i++)
      {
         for(int j = 0; j < stride; j++)
         {
            *destPtr++ = *srcPtr;
            srcPtr += xstep;
         }
         srcPtr += ystep;
      }
      downloadData(downloadBuffer + 65536);
   }
}

void TextureCache::downloadLightMap(GFXLightMap *map, int lmapWidth, int lmapHeight)
{
   allowSubSampling = false;
   calcLodAndAspectRatio(lmapWidth, lmapHeight, 1);
   allowSubSampling = true;
   curEntry->textureFormat = GR_TEXFMT_ARGB_4444;
   curEntry->paletteIndex = 0xFFFFFFFF;
   advanceCurrentTexturePtr();

	int i, j;
	UInt16 *srcPtr = &(map->data);
   UInt16 *dbuff = (UInt16 *) gfxTextureCache.allocateChunk(lmapWidth * lmapHeight * 2);

	UInt16 *dstPtr = dbuff;
	for(j = 0; j < map->size.y; j++)
	{
		for(i = 0; i < map->size.x; i++)
			*dstPtr++ = *srcPtr++;
		dstPtr += lmapWidth - map->size.x;
	}
   downloadData(dbuff);
}



// 0x62a5c0: no palIndex temporary: the compare reads curEntry->paletteIndex directly
void TextureCache::activate(GFXSurface *sfc, bool skipPalette)
{
   // check if we need to download a different palette
   if(!skipPalette)
   {
      if(curEntry->paletteIndex != curPaletteIndex)
      {
         GFXPalette::MultiPalette *mp = sfc->pPalette->findMultiPalette(curEntry->paletteIndex);
         GuTexTable t;

         for(int i = 0; i < 256; i++)
         {
            PALETTEENTRY color = mp->color[i];
            t.palette.data[i] = (UInt32(color.peRed)   << 16) |
                                (UInt32(color.peGreen) << 8 ) |
                                (UInt32(color.peBlue) );
         }
         grTexDownloadTable(0, GR_TEXTABLE_PALETTE, (void *) &t);
         curPaletteIndex = curEntry->paletteIndex;
         GFXMetrics.numPaletteDLs++;
      }
   }

   if(changed)
   {
      GrTexInfo ti;
      ti.smallLod = curEntry->smallLod;
      ti.largeLod = curEntry->largeLod;
      ti.aspectRatio = curEntry->aspectRatio;
      ti.format = curEntry->textureFormat;
      grTexSource(curTMU, curEntry->texAddress, GR_MIPMAPLEVELMASK_BOTH, &ti);
   }
}

TextureCache::TextureCache(int tmuc, int in_tableSize)
{
   frameU = 1;
   curTMU = 0;
   curEntry = NULL;
   tmuCount = tmuc;
   if(tmuCount > MAX_TMUS)
      tmuCount = MAX_TMUS;
	tableSize = in_tableSize;
	downloadBuffer = new BYTE[174762]; // Maximum 256x256x16 image mip-mapped to 1x1
   TextureCacheEntry **p, **q;

   for(int i = 0; i < tmuCount; i++)
   {
      tmu[i].wrapCount = 0;
      q = p = new TextureCacheEntry*[tableSize];
      tmu[i].entryTable = p;
      int n = tableSize;
      q = p;
      while(n--)
         *q++ = NULL;

      tmu[i].minTexAddress = grTexMinAddress(i);
      tmu[i].maxTexAddress = grTexMaxAddress(i);

      tmu[i].minTexAddress = (tmu[i].minTexAddress + 7) & ~7;
      tmu[i].maxTexAddress = tmu[i].maxTexAddress & ~7;
      tmu[i].curTexAddress = tmu[i].minTexAddress;
      tmu[i].lastEntry = NULL;
   }
}

void TextureCache::flush()
{
   // 1.000: every TMU's hash table is emptied
   curEntry = NULL;
   for(int i = 0; i < tmuCount; i++)
   {
      tmu[i].lastEntry = NULL;
      for(int j = 0; j < tableSize; j++)
      {
         TextureCacheEntry *e = tmu[i].entryTable[j];
         while(e)
         {
            TextureCacheEntry *n = e->next;
            delete e;
            e = n;
         }
         tmu[i].entryTable[j] = NULL;
      }
   }
}

TextureCache::~TextureCache()
{
   flush();
   for(int i = 0; i < tmuCount; i++)
      delete [] tmu[i].entryTable;
	delete [] downloadBuffer;
}

//----------------------------------------------------------------------------
//----------------------------------------------------------------------------

inline int HandleCache::HashHandle(GFXTextureHandle tex)
{
	int k = tex.key[0] ^ tex.key[1];
	return (k >> 16) ^ (k & 0xFFFF);
}

inline Bool HandleCache::HandleEqual(GFXTextureHandle t1, GFXTextureHandle t2)
{
	return (t1.key[0] == t2.key[0]) && (t1.key[1] == t2.key[1]);
}


void HandleCache::touch(HandleCacheEntry *entry)
{
	entry->next->prev = entry->prev;
	entry->prev->next = entry->next;

	entry->next = freeListTail;
	entry->prev = freeListTail->prev;

	freeListTail->prev = entry;
	entry->prev->next = entry;
}

HandleCacheEntry* HandleCache::getFreeEntry()
{
	HandleCacheEntry *ret = freeListHead->next;
	if(ret->lMap)
	{
		gfxLightMapCache.release(ret->lMap);
		ret->lMap = 0;
	}

	int index = HashHandle(ret->handle) & (entryTableSize - 1);
	HandleCacheEntry **walk = &entryTable[index];
	while(*walk)
	{
		if(*walk == ret)
		{
			*walk = ret->hashLink;
			break;
		}
		walk = &((*walk)->hashLink);
	}
	touch(ret);
	currentEntry = ret;

   ret->flags = 0;
   ret->bmp   = NULL;

	return ret;
}

void HandleCache::HashInsert(HandleCacheEntry *tce)
{
	int index = HashHandle(tce->handle) & (entryTableSize - 1);
	tce->hashLink = entryTable[index];
	entryTable[index] = tce;
}

Bool HandleCache::setTextureHandle(GFXTextureHandle handle)
{
	int index = HashHandle(handle) & (entryTableSize - 1);
	currentEntry = entryTable[index];
	while(currentEntry)
	{
		if(HandleEqual(currentEntry->handle, handle))
			break;
		currentEntry = currentEntry->hashLink;
	}
	if(currentEntry != NULL)
	{
		touch(currentEntry);
		return TRUE;
	}
	return FALSE;
}

HandleCache::HandleCache(int numHandles, int handleHashTableSize)
  : m_numHandles(numHandles)
{
	curCbKey = 1;

	array = new HandleCacheEntry[numHandles];
   int i;
	for(i = 0; i < numHandles;i++)
	{
		array[i].next = array + i + 1;
		array[i].prev = array + i - 1;
		array[i].lMap = NULL;
	}
	array[0].prev = NULL;
	array[numHandles-1].next = NULL;
		
	entryTableSize = handleHashTableSize;
	entryTable = new HandleCacheEntry*[entryTableSize];
	for(i = 0; i < entryTableSize; i++)
		entryTable[i] = NULL;
	freeListHead = array;
	freeListTail = array + numHandles - 1;
	currentEntry = NULL;
}

//@WRITTEN 0x0063b5bc HandleCache::~HandleCache
HandleCache::~HandleCache()
{
	delete[] array;
	delete[] entryTable;
}

void HandleCache::flush()
{
   currentEntry = NULL;
   int i;
   for(i = 0; i < entryTableSize;i++)
      entryTable[i] = NULL;
   
   // Whip through and release all the lightmaps...
   //
   for (i = 0; i < m_numHandles; i++) {
      if (array[i].lMap != NULL) {
		   gfxLightMapCache.release(array[i].lMap);
         array[i].lMap  = NULL;
         array[i].flags = 0;
      }
   }

#ifdef DEBUG
   GFXMetrics.numTMU0Wraps = 0;
   GFXMetrics.numTMU1Wraps = 0;
#endif
}

};