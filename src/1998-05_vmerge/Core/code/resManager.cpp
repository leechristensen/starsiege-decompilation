//------------------------------------------------------------------------------
// Description
//
// $Workfile$
// $Revision$
// $Author  $
// $Modtime $
//
//------------------------------------------------------------------------------

// The resource manager of the first half of 1998, written from binaries (no
// source of this revision is known): a thread that loads resources queued for
// it and purges the ones whose time is up, the volumes in a vector of at most
// MaxVolumeListEntries, the resource types registered in a sorted vector.
//
// What each part rests on (reference/tools/README.md, "The debug builds"):
// - the code, its asserts compiled out, is the first Alpha Tech Release's
//   (linked Feb 21 1998, Borland C++ 5.02): every function of this file is that
//   executable's byte for byte, in this order, 0x0046ca0c to 0x0046dbf0; 40 of
//   the 45 are also the second's (Jul 1998), which has a longer destructor, a
//   volume list of 100, and its own openStream by name, add and findMatches;
// - VMerge.exe (May 1998, a debug build) keeps the static constructor and
//   destructor, the lower bound, ResourceType::typeof, ResourceManager::add and
//   ::remove of the types: those are VMerge's own byte for byte, asserts and
//   their lines (138; 340, 341, 347; 369) included, and so is the unit's _DATA,
//   where the strings of every assert below stand in this order and, after them,
//   tVector.h's for the Vector members these functions call, in the order they
//   first call them;
// - ours: the asserts' conditions in the functions VMerge's link discards, the
//   blank lines that keep the kept functions' asserts on their lines, the
//   names no string gives (VolumeList, ResourceLink, findVolume, openStream,
//   lockResource, queue, setPurgeTime, the members), the comments, and that
//   "pending", of the two functions it can be, is the one for a resource with no lock.

#include <base.h>
#include <streams.h>
#include <stdlib.h>
#include <stdio.h>
#include <ctype.h>
#include <new.h>
#include <tVector.h>
#include "resManager.h"

class ResourceTypeVector: public VectorPtr<ResourceType*>
{
public:
   iterator lowerBound(DWORD type);
   ResourceType* find(DWORD type);
};

static ResourceTypeVector *typeList = NULL;

extern int gfxResTypes;
int forcelink = gfxResTypes;

static ResourceTypeRawData       _resDat(".dat");
static ResourceTypeStaticRawData _resSDt(".sdt");

//------------------------------------------------------------------------------
ResourceTypeVector::iterator ResourceTypeVector::lowerBound(DWORD type)
{
   int len = end() - begin();
   int half;
   iterator first = begin();
   iterator middle;

   while (len > 0)
   {
      half = len / 2;
      middle = first + half;
      if ((*middle)->getType() >= type)
         len = half;
      else
      {
         first = middle + 1;
         len = len - half - 1;
      }
   }
   return first;
}

ResourceType* ResourceTypeVector::find(DWORD type)
{
   iterator itr = lowerBound(type);
   if (itr != end() && (*itr)->getType() == type)
      return *itr;
   return NULL;
}

//------------------------------------------------------------------------------
ResourceObject::ResourceObject()
{
   id        = INVALID_ID;
   name      = "";
   timeout   = 0;
   type      = NULL;
   rm        = NULL;
   lockCount = 0;
   resource  = NULL;
}

ResourceObject::ResourceObject(ResourceManager *_rm, ResourceType *_type, const char *_name, DWORD _id)
{
   id        = _id;
   name      = _name;
   timeout   = GetTickCount();
   type      = _type;
   rm        = _rm;
   lockCount = 0;
   resource  = NULL;
}

void ResourceObject::construct(StreamIO *stream, int size)
{
   AssertFatal(type, "ResourceObject::construct: NULL resource object type.");
   AssertFatal(!resource, "ResourceObject::construct: NON-NULL resource data pointer.");
   resource = type->construct( stream, size );
}

void ResourceObject::destruct()
{
   AssertFatal(type, "ResourceObject::construct: NULL resource object type.");

   // If the resource was not loaded because of an error, the resource
   // pointer will be NULL
   if (resource) {
      type->destruct( resource );
      resource = NULL;
   }
}

//------------------------------------------------------------------------------
DWORD ResourceType::typeof( const char *name )
{
   DWORD type = INVALID_ID;
   char *d = (char*)&type;
   const char *s = strrchr( name, '.' );
   AssertFatal(s && strlen(s + 1) <= 4, avar("ResourceType::typeof: name has no extension or extension > 4 characters.  (%s)", name));
   s++;
   while(*s)
      *d++ = tolower(*s++);
   return (type);
}

//------------------------------------------------------------------------------
ResourceManager::ResourceManager()
{
   purgeTime = INFINITE;
   hEvents[1] = CreateEvent(NULL, FALSE, FALSE, NULL);
   startThread();
}

ResourceManager::~ResourceManager()
{
   purge(true);
   if (hEvents[1])
      CloseHandle(hEvents[1]);
}

//------------------------------------------------------------------------------
bool VolumeListEntry::open(const char *_searchPath)
{
   if (!_searchPath)
      return false;
   strcpy(fileName, "");
   strcpy(searchPath, _searchPath);
   stream.setSearchPath(searchPath);
   return true;
}

bool VolumeListEntry::open(const char *_fileName, const char *_searchPath)
{
   AssertFatal(strlen(_fileName) < MaxFileNameLength, "VolumeListEntry::open: File name too long");
   strcpy(fileName, _fileName);
   if (stream.openVolume(fileName))
   {
      if (_searchPath)
      {
         AssertFatal(strlen(_searchPath) < MaxSearchPathLength, "VolumeListEntry::open: Search path too long");
         strcpy(searchPath, _searchPath);
         stream.setSearchPath(searchPath);
      }
      else
         searchPath[0] = 0;
      return true;
   }
   return false;
}

VolumeListEntry::VolumeListEntry()
{
   refCount = 0;
}

VolumeListEntry::~VolumeListEntry()
{
}

void VolumeListEntry::close()
{
   refCount = 0;
   stream.closeVolume();
}

//------------------------------------------------------------------------------
VolumeList::VolumeList()
{
   reserve(MaxVolumeListEntries);
}

VolumeList::~VolumeList()
{
   for (iterator itr = begin(); itr != end(); itr++)
      itr->~VolumeListEntry();
}

VolumeListEntry* VolumeList::find(const char *fileName)
{
   for (iterator itr = begin(); itr != end(); itr++)
      if (itr->refCount && !stricmp(itr->fileName, fileName))
         return itr;
   return NULL;
}

VolumeListEntry* VolumeList::alloc()
{
   for (iterator itr = begin(); itr != end(); itr++)
      if (!itr->refCount)
         return itr;
   AssertFatal(size() < MaxVolumeListEntries, "MaxVolumeListEntries exhausted, please increase (in resManager.h)");
   increment();
   return new(&last()) VolumeListEntry;
}

//------------------------------------------------------------------------------
VolumeListEntry* ResourceManager::addVolume(const char *volumeName, const char *searchPath)
{
   VolumeListEntry *volume;
   volumeLock.acquire();
   if (volumeName)
   {
      volume = volumeList.find(volumeName);
      if (!volume)
      {
         volume = volumeList.alloc();
         if (!volume || !volume->open(volumeName, searchPath))
         {
            volumeLock.release();
            return NULL;
         }
      }
   }
   else
   {
      volume = volumeList.alloc();
      if (!volume || !volume->open(searchPath))
      {
         volumeLock.release();
         return NULL;
      }
   }
   volume->refCount++;
   volumeLock.release();
   return volume;
}

void ResourceManager::removeVolume(VolumeListEntry *volume)
{
   AssertFatal(volume, "ResourceManager::remove: NULL pointer");
   AssertFatal(volume->refCount, "ResourceManager::remove: 0 ref count vol");
   volumeLock.acquire();
   if (--volume->refCount == 0)
      volume->close();
   volumeLock.release();
   purge(true);
}

//------------------------------------------------------------------------------
// (the lines to 335 and 352 to 366 are blank: the asserts of the two functions
// that follow are on lines 340, 341, 347 and 369 in VMerge.exe; what stood here
// is not known)






















































void ResourceManager::add(ResourceType *type)
{
   if (!typeList)
      typeList = new ResourceTypeVector;
   AssertFatal(typeList, "ResourceManager::add: unable to alloc type list.");
   AssertFatal(type, "ResourceManager::add: NULL pointer");
   VectorPtr<ResourceType*>::iterator itr = typeList->lowerBound(type->getType());
   // VMerge's debug code has this test; the alphas' release code has no compare
#ifdef DEBUG
   if (itr != typeList->end())
   {
      AssertFatal((*itr)->getType() != type->getType(), "ResourceManager::add:  type has already been registered.");
   }
#endif
   typeList->insert(itr, type);
}















void ResourceManager::remove(ResourceType *type)
{
   AssertFatal(type, "ResourceManager::remove: NULL pointer");
   if (typeList)
   {
      VectorPtr<ResourceType*>::iterator itr = typeList->lowerBound(type->getType());
      if ((*itr)->getType() == type->getType())
         typeList->erase(itr);
   }
}

//------------------------------------------------------------------------------
VolumeListEntry* ResourceManager::findVolume(const char *fileName)
{
   for (VolumeList::iterator itr = volumeList.begin(); itr != volumeList.end(); itr++)
      if (itr->refCount)
      {
         VolumeRStream *vol = &itr->stream;
         StreamIO *stream = vol->openStream(fileName, true);
         if (stream)
         {
            stream->close();
            return itr;
         }
      }
   return NULL;
}

bool ResourceManager::openStream(const char *fileName, StreamIO **stream, int *size, bool checkDiskFirst)
{
   for (VolumeList::iterator itr = volumeList.begin(); itr != volumeList.end(); itr++)
      if (itr->refCount)
      {
         VolumeRStream *vol = &itr->stream;
         *stream = vol->openStream(fileName, checkDiskFirst);
         if (*stream)
         {
            *size = vol->getSize();
            return true;
         }
      }
   return false;
}

bool ResourceManager::openStream(DWORD id, StreamIO **stream, int *size)
{
   for (VolumeList::iterator itr = volumeList.begin(); itr != volumeList.end(); itr++)
      if (itr->refCount)
      {
         VolumeRStream *vol = &itr->stream;
         *stream = vol->openStream(id);
         if (*stream)
         {
            *size = vol->getSize();
            return true;
         }
      }
   return false;
}

bool ResourceManager::loadResource(ResourceObject *obj, bool checkDiskFirst)
{
   AssertFatal(obj, "ResourceManager::loadResource: NULL obj pointer.");
   if (!obj->resource)
   {
      StreamIO *stream = NULL;
      int size;
      volumeLock.acquire();
      if (obj->resource)
      {
         volumeLock.release();
         return true;
      }
      obj->timeout = 0;
      if (obj->name)
         openStream(obj->name, &stream, &size, checkDiskFirst);
      else
         openStream(obj->id, &stream, &size);
      if (stream)
      {
         obj->construct(stream, size);
         stream->close();
      }
      volumeLock.release();
   }
   return obj->resource != NULL;
}

void ResourceManager::lockResource(ResourceObject *obj, bool pend, bool checkDiskFirst)
{
   obj->lockCount++;
   if (obj->resource)
   {
      if (obj->lockCount == 1)
         obj->unlink();
   }
   else if (pend)
      queue(obj);
   else
      loadResource(obj, checkDiskFirst);
}

void ResourceManager::pending(ResourceObject *obj)
{
   AssertFatal(obj->lockCount == 0, "ResourceManager::pending: lock count not ZERO.");
   ResourceLink *walk = &timeoutList;
   while (walk->next)
   {
      if (walk->next->timeout > obj->timeout)
         break;
      walk = walk->next;
   }
   obj->linkAfter(walk);
}

void ResourceManager::queue(ResourceObject *obj)
{
   pendingLock.acquire();
   pendingList.push_front(obj);
   pendingLock.release();
   SetEvent(hEvents[1]);
}

//------------------------------------------------------------------------------
int ResourceManager::getSize(DWORD id)
{
   int size = -1;
   volumeLock.acquire();
   for (VolumeList::iterator itr = volumeList.begin(); itr != volumeList.end(); itr++)
      if (itr->refCount)
         if ((size = itr->stream.getSize(id)) != -1)
            break;
   volumeLock.release();
   return size;
}

int ResourceManager::getSize(const char *fileName)
{
   int size = -1;
   if (!fileName)
      return 0;
   volumeLock.acquire();
   for (VolumeList::iterator itr = volumeList.begin(); itr != volumeList.end(); itr++)
      if (itr->refCount)
         if ((size = itr->stream.getSize(fileName)) != -1)
            break;
   volumeLock.release();
   return size;
}

void* ResourceManager::lock(DWORD id)
{
   void *data = NULL;
   volumeLock.acquire();
   for (VolumeList::iterator itr = volumeList.begin(); itr != volumeList.end(); itr++)
      if (itr->refCount)
         if ((data = itr->stream.lock(id)) != NULL)
            break;
   volumeLock.release();
   return data;
}

void* ResourceManager::lock(const char *fileName)
{
   void *data = NULL;
   if (!fileName)
      return NULL;
   volumeLock.acquire();
   for (VolumeList::iterator itr = volumeList.begin(); itr != volumeList.end(); itr++)
      if (itr->refCount)
         if ((data = itr->stream.lock(fileName)) != NULL)
            break;
   volumeLock.release();
   return data;
}

void ResourceManager::unlock(ResourceObject *obj, int msDelay)
{
   if (obj)
   {
      AssertFatal(obj->lockCount > 0, "ResourceManager::unlock: lock count is zero.");
      msDelay = msDelay ? msDelay : obj->type->getTimeoutDelay();
      obj->timeout = max(obj->timeout, (int)GetTickCount()+msDelay );
      if (--obj->lockCount == 0)
         pending(obj);
   }
}

//------------------------------------------------------------------------------
ResourceObject* ResourceManager::load(DWORD id, DWORD type, bool block)
{
   ResourceObject *obj = dictionary.find(id);
   if (!obj)
   {
      ResourceType *resType = typeList->find(type);
      AssertFatal(resType, avar("ResourceManager::lock: unknown resource type .%4s", (char*)&type));
      ResourceObject res(this, resType, NULL, id);
      obj = dictionary.insert(res);
   }
   lockResource(obj, !block, true);
   return obj;
}

ResourceObject* ResourceManager::load(const char *fileName, bool block, bool checkDiskFirst)
{
   if (!fileName)
      return NULL;
   ResourceObject *obj = dictionary.find(fileName);
   if (!obj)
   {
      DWORD type = ResourceType::typeof(fileName);
      ResourceType *resType = typeList->find(type);
      AssertFatal(resType, avar("ResourceManager::lock: unknown resource type .%4s", (char*)&type));
      ResourceObject res(this, resType, fileName, INVALID_ID);
      obj = dictionary.insert(res);
   }
   lockResource(obj, !block, checkDiskFirst);
   return obj;
}

ResourceObject* ResourceManager::find(const char *fileName)
{
   if (!fileName)
      return NULL;
   return dictionary.find(fileName);
}

bool ResourceManager::add(DWORD type, const char *name, void *resource, bool extraLock)
{
   ResourceType *resType = typeList->find(type);
   if (resType)
   {
      ResourceObject res(this, resType, name, INVALID_ID);
      ResourceObject *obj = dictionary.insert(res);
      obj->resource = resource;
      obj->lockCount = extraLock ? 2 : 1;
      unlock(obj);
      return true;
   }
   return false;
}

//------------------------------------------------------------------------------
void ResourceManager::setPurgeTime(int ms)
{
   purgeTime = ms;
}

void ResourceManager::purge( bool force )
{
   int time = GetTickCount();
   ResourceObject *obj;
   while ((obj = timeoutList.next) != NULL && (force || time > obj->timeout))
   {
      obj->unlink();
      obj->destruct();
   }
}

void ResourceManager::purge( ResourceObject *obj )
{
   AssertFatal(obj->lockCount == 0, "ResourceManager::purge: handle lock count is not ZERO.");
   obj->unlink();
   obj->destruct();
}

//------------------------------------------------------------------------------
int ResourceManager::threadProcess()
{
   hEvents[0] = getStopEvent();
   while (1)
   {
      switch (WaitForMultipleObjects(2, hEvents, FALSE, purgeTime))
      {
         case WAIT_OBJECT_0 + 1:
            while (pendingList.size())
            {
               pendingLock.acquire();
               ResourceObject *obj = pendingList.last();
               pendingList.pop_back();
               pendingLock.release();
               loadResource(obj, true);
            }
            break;
         case WAIT_TIMEOUT:
            purge(false);
            break;
         case WAIT_OBJECT_0:
         default:
            return (1);
      }
   }
}

int ResourceManager::findMatches( FindMatch *pFM )
{
   volumeLock.acquire();
   for (int i = 0; i < volumeList.size() && !pFM->isFull(); i++)
      if (volumeList[i].refCount)
         volumeList[i].stream.findMatches(pFM);
   volumeLock.release();
   return pFM->numMatches();
}
