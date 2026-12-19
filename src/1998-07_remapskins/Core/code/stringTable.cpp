#include "types.h"
#include "base.h"
#include "stringTable.h"
#include "stdlib.h"

#ifdef _MSC_VER
#include <malloc.h>
#else
#include <alloc.h>
#endif

#define ST_INIT_SIZE 29

//---------------------------------------------------------------
//
// DataChunker functions
//
//---------------------------------------------------------------

DataChunker::DataChunker()
{
   curBlock = new DataBlock;
   curBlock->next = NULL;
   curBlock->curIndex = 0;
}

DataChunker::~DataChunker()
{
   while(curBlock)
   {
      DataBlock *temp = curBlock->next;
      delete curBlock;
      curBlock = temp;
   }
}

void *DataChunker::alloc(int size)
{
   if(size + curBlock->curIndex > ChunkSize)
   {
      DataBlock *temp = new DataBlock;
      temp->next = curBlock;
      temp->curIndex = 0;
      curBlock = temp;
   }
   void *ret = curBlock->data + curBlock->curIndex;
   curBlock->curIndex += (size + 3) & ~3; // dword align
   return ret;
}

//---------------------------------------------------------------
//
// StringTable functions
//
//---------------------------------------------------------------

unsigned int HashString(const char *str)
{
	unsigned int ret = 0;
   char c;
   while((c = *str++) != 0) {
      c = tolower(c);
		ret <<= 1;
		ret ^= (c * c);
	}
	return ret;
}

StringTable::StringTable()
{
	int i;
	
	buckets = (Node **) malloc(ST_INIT_SIZE * sizeof(Node *));
	for(i = 0; i < ST_INIT_SIZE; i++) {
		buckets[i] = 0;
	}
	numBuckets = ST_INIT_SIZE;
	itemCount = 0;
}

StringTable::~StringTable()
{
   free(buckets);
}

StringTableEntry StringTable::insert(const char * val, bool caseSens)
{
	Node **walk, *temp;
	char *ret = 0;
	unsigned int key = HashString(val);
	walk = &buckets[key % numBuckets];
	while((temp = *walk) != NULL)	{
      if(caseSens) {
         if(!strcmp(temp->val, val)) {
            ret = temp->val;
            break;
         }
      }
      else if(!caseSens && !stricmp(temp->val, val)) {
   		ret = temp->val;
         break;
      }
		walk = &(temp->next);
	}
	if(!*walk) {
		*walk = (Node *) mempool.alloc(sizeof(Node));
		(*walk)->next = 0;
      (*walk)->val = (char *) mempool.alloc(strlen(val) + 1);
      strcpy((*walk)->val, val);
		ret = (*walk)->val;
		itemCount ++;
	}
	if(itemCount > 2 * numBuckets) {
		resize(4 * numBuckets - 1);
	}
	return ret;
}

void StringTable::resize(int newSize)
{
	Node *head = NULL, *walk, *temp;
	int i;
   // reverse individual bucket lists
   // we do this because new strings are added at the end of bucket
   // lists so that case sens strings are always after their
   // corresponding case insens strings

	for(i = 0; i < numBuckets; i++) {
		walk = buckets[i];
      while(walk)
      {
         temp = walk->next;
         walk->next = head;
         head = walk;
         walk = temp;
      }
	}
	buckets = (Node **) realloc(buckets, newSize * sizeof(Node));
	for(i = 0; i < newSize; i++) {
		buckets[i] = 0;
	}
	numBuckets = newSize;
   walk = head;
	while(walk) {
		unsigned int key;
		Node *temp = walk;
		
		walk = walk->next;
		key = HashString(temp->val);
		temp->next = buckets[key % newSize];
		buckets[key % newSize] = temp;
	}
}

