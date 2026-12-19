//------------------------------------------------------------------------------
// Description
//
// $Workfile$
// $Revision$
// $Author  $
// $Modtime $
//
//------------------------------------------------------------------------------

// The tag dictionary as VMerge.exe (May 1998) links it, written from the binary:
// a persistent object (tag 'TGD2') read from a binary .btag or an ascii .ttag
// resource, its entries' defines and strings kept as offsets into two character
// vectors and sorted by id.  Its type descriptors name TagDictionary::TagEntry and
// ResourceTypeTagDictionary.

#ifndef _TAGDICTIONARY_H_
#define _TAGDICTIONARY_H_

#include <persist.h>
#include <tVector.h>
#include <resManager.h>

class TagDictionary: public Persistent::Base
{
public:
   struct TagEntry
   {
      int id;
      int define;    // offset in defines
      int string;    // offset in strings
   };

private:
   mutable CRITICAL_SECTION cs;
   Vector<TagEntry>  entries;
   Vector<char>      defines;
   Vector<char>      strings;
   Vector<TagEntry*> sorted;

   static int __cdecl compare(const void *a, const void *b);
   void sort();
   void verify() const;
   Error readAscii(StreamIO &s);
   int addDefine(const char *define);
   int addString(const char *string);
   TagEntry* const* lowerBound(int id) const;
   static bool match(const char *pattern, const char *str);

public:
   TagDictionary();
   ~TagDictionary();

   void clear();
   void addEntry(int id, const char *define, const char *string);
   int  writeHeader(StreamIO &s);

   const char* getDefine(const TagEntry *entry) const { return defines.address() + entry->define; }
   const char* getString(const TagEntry *entry) const { return strings.address() + entry->string; }

   const TagEntry* find(int id) const;
   const char* idToString(int id) const;
   const char* idToDefine(int id) const;
   int defineToId(const char *define) const;

   // get IDs such that minID < IDs < maxID
   void findIDs(Vector<int> &v, int minID, int maxID) const;
   void findStrings(Vector<int> &v, const char *pattern) const;
   void findDefines(Vector<int> &v, const char *pattern) const;

   void merge(const TagDictionary &td);

   DECLARE_PERSISTENT(TagDictionary);
   DECLARE_PERSISTENT_IDFUNC(TagDictionary);
   Error read(StreamIO &s, int version, int user);
   Error write(StreamIO &s, int version, int user);
};


//------------------------------------------------------------------------------
class ResourceTypeTagDictionary: public ResourceType
{
public:
   ResourceTypeTagDictionary(const char *ext = ".ttag"):
      ResourceType( ResourceType::typeof(ext) )  { }
   void* construct(StreamIO *stream, int)
   {
      Persistent::Base::Error err;
      return (void*)Persistent::Base::load(*stream, &err);
   }
   void destruct(void *p)
      { delete (TagDictionary*)p; }
};

#endif //_TAGDICTIONARY_H_
