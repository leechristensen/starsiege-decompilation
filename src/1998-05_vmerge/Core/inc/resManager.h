//------------------------------------------------------------------------------
// Description
//
// $Workfile$
// $Revision$
// $Author  $
// $Modtime $
//
//------------------------------------------------------------------------------

// The resource manager of the first half of 1998, written from binaries
// (resManager.cpp says which and what each part rests on): the classes'
// layouts and the inlines are the first Alpha Tech Release's code's; the
// class and function names VMerge.exe's assert strings give are VolumeListEntry,
// MaxVolumeListEntries, ResourceObject, ResourceType, ResourceManager and its
// add, remove, loadResource, pending, lock, unlock and purge; the other names
// are ours.  The header brings in coreRes.h: every unit that includes it has
// the raw data types' ".dat" and ".sdt" default arguments in its _DATA.

#ifndef _RESMANAGER_H_
#define _RESMANAGER_H_

#include <types.h>
#include <tVector.h>
#include <threadBase.h>
#include <lock.h>
#include <volstrm.h>

#define RES_DEFAULT_TIMEOUT (5*60*1000)   //5-minutes

class StreamIO;
class DLLAPI ResourceType;
class DLLAPI ResourceManager;
class DLLAPI ResourceObject;

#define INVALID_ID ((DWORD)(~0))

//------------------------------------------------------------------------------

class DLLAPI VolumeListEntry
{
public:
   enum Constants
   {
      MaxFileNameLength = 256,
      MaxSearchPathLength = 256,
   };
   int refCount;
   VolumeRStream stream;
   char fileName[MaxFileNameLength];
   char searchPath[MaxSearchPathLength];

   VolumeListEntry();
   ~VolumeListEntry();
   bool open(const char *searchPath);
   bool open(const char *fileName, const char *searchPath);
   void close();
};

class DLLAPI VolumeList: public Vector<VolumeListEntry>
{
public:
   enum Constants
   {
      MaxVolumeListEntries = 20,          // February 1998's; July's is 100, May's is not known
   };
   VolumeList();
   ~VolumeList();
   VolumeListEntry* find(const char *fileName);
   VolumeListEntry* alloc();
};


//------------------------------------------------------------------------------

class DLLAPI ResourceLink
{
public:
   ResourceObject *next, *prev;

   ResourceLink() { next = prev = NULL; }
   ~ResourceLink() { unlink(); }

   void unlink();
   void linkAfter(ResourceLink* res);
};

class DLLAPI ResourceObject: public ResourceLink
{
public:
   DWORD id;
   const char *name;
   ResourceType *type;
   ResourceManager *rm;
   int lockCount;
   void *resource;
   int timeout;

   ResourceObject();
   ResourceObject(ResourceManager *rm, ResourceType *type, const char *name, DWORD id);

   void construct(StreamIO *stream, int size);
   void destruct();
};

inline void ResourceLink::unlink()
{
   if (next)
      next->prev = prev;
   if (prev)
      prev->next = next;
   next = prev = 0;
}

inline void ResourceLink::linkAfter(ResourceLink* res)
{
   unlink();
   prev = (ResourceObject*)res;
   if ((next = res->next) != 0)
      next->prev = (ResourceObject*)this;
   res->next = (ResourceObject*)this;
}


//------------------------------------------------------------------------------
template <class T>
class Resource
{
private:
   ResourceObject *obj;
   void _lock();
   void _unlock();

public:
   Resource() : obj(NULL) { ; }
   Resource(ResourceObject *p) : obj(p) { ; }
   Resource(const Resource &res) : obj(res.obj) { _lock(); }
   ~Resource() { unlock(); }

   const char *getFileName() const { return (obj ? obj->name : NULL); }

   Resource& operator= (ResourceObject *p) { _unlock(); obj = p; return *this; }
   Resource& operator= (const Resource &r) { _unlock(); obj = r.obj; _lock(); return *this; }

   operator bool() const { return ((obj != NULL) && (obj->resource != NULL)); }
   T* operator->()   { return (T*)obj->resource; }
   T& operator*()    { return *((T*)obj->resource); }
   operator T*()     { return (obj) ? (T*)obj->resource : (T*)NULL; }
   T const * operator->() const  { return (T const *)obj->resource; }
   T const & operator*() const   { return *((T const *)obj->resource); }
   operator T const *() const    { return (obj) ? (T const *)obj->resource :  (T const *)NULL; }
   void unlock(int ms=0);
   void purge();
};

template<class T>
inline void Resource<T>::unlock( int ms )
{
   if (obj) {
      obj->rm->unlock( obj, ms );
      obj=NULL;
   }
}

template<class T>
inline void Resource<T>::purge()
{
   if (obj) {
      obj->rm->unlock( obj, 0);
      if (obj->lockCount == 0)
         obj->rm->purge(obj);
      obj = NULL;
   }
}
template <class T>
inline void Resource<T>::_lock()
{
   if (obj)
      obj->lockCount++;
}

template <class T>
inline void Resource<T>::_unlock()
{
   if (obj)
      obj->rm->unlock( obj );
}

//------------------------------------------------------------------------------
class DLLAPI ResDictionary
{
   void *table;
public:
   ResDictionary();
   ~ResDictionary();

   ResourceObject* insert(ResourceObject &obj);
   ResourceObject* find(const char *name);
   ResourceObject* find(DWORD id);
};


//------------------------------------------------------------------------------
class DLLAPI ResourceManager: public ThreadBase
{
private:
   Lock volumeLock;
   Lock pendingLock;
   HANDLE hEvents[2];                        // the thread's stop event, and one set when a load is queued
   VolumeList volumeList;
   VectorPtr<ResourceObject*> pendingList;   // the resources the thread is to load
   ResDictionary dictionary;                 // every resource, by name and by id
   ResourceLink timeoutList;                 // the unlocked resources, the first to time out first
   int purgeTime;

   VolumeListEntry* findVolume(const char *fileName);
   bool openStream(const char *fileName, StreamIO **stream, int *size, bool checkDiskFirst);
   bool openStream(DWORD id, StreamIO **stream, int *size);
   bool loadResource(ResourceObject *obj, bool checkDiskFirst);
   void lockResource(ResourceObject *obj, bool pend, bool checkDiskFirst);
   void pending(ResourceObject *obj);
   void queue(ResourceObject *obj);
   int threadProcess();
public:
   ResourceManager();
   ~ResourceManager();

   VolumeListEntry* addVolume(const char *volumeName, const char *searchPath);
   void removeVolume(VolumeListEntry *volume);

   int getSize(DWORD id);
   int getSize(const char *fileName);
   void* lock(DWORD id);
   void* lock(const char *fileName);
   void unlock(ResourceObject*, int msDelay=0);

   ResourceObject* load(DWORD id, DWORD type, bool block);
   ResourceObject* load(const char *fileName, bool block, bool checkDiskFirst);
   ResourceObject* find(const char *fileName);
   bool add(DWORD type, const char *name, void *resource, bool extraLock);

   void setPurgeTime(int ms);
   void purge( bool force=false );
   void purge( ResourceObject *obj );

   int findMatches( FindMatch *pFM );

   static void add(ResourceType *type);
   static void remove(ResourceType *type);
};


//------------------------------------------------------------------------------
class DLLAPI ResourceType
{
private:
   DWORD type;
   int timeoutDelay;
public:
   ResourceType(DWORD _type)
   {
      type = _type;
      timeoutDelay = RES_DEFAULT_TIMEOUT;
      ResourceManager::add(this);
   }
   ~ResourceType() { ResourceManager::remove(this); }

   DWORD getType() { return type; }
   int   getTimeoutDelay() { return timeoutDelay; }

   static DWORD typeof( const char *name );

   // User must provide construct/destruct functionallity
   virtual void* construct(StreamIO *stream, int size) = 0;
   virtual void  destruct(void *) = 0;
};

#include <coreRes.h>

#endif //_RESMANAGER_H_
