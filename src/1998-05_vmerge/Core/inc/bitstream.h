#ifndef _H_BITSTREAM_
#define _H_BITSTREAM_

#include "streamio.h"

// BitStream as of early 1998 (bitstream.cpp says where it is from): three
// members, no error flag or limits, the string functions its own.

class DLLAPI BitStream : public StreamIO
{
   BYTE *dataPtr;
   int bitNum;
   int bufSize;
public:

   void setBuffer(void *bufPtr, int bufSize);
   BYTE *getBytePtr();

   int  getCurPos();

   BitStream(void *bufPtr, int bufSize) { setBuffer(bufPtr, bufSize); }
   void clear();
   
   void writeInt(int value, int bitCount);
   int readInt(int bitCount);

   void writeBits(int bitCount, const void *bitPtr);
   void readBits(int bitCount, void *bitPtr);
   bool writeFlag(bool val);
   bool readFlag();

   void setBit(int bitCount, bool set);
   bool testBit(int bitCount);

   bool isFull() { return bitNum > (bufSize << 3); }

	using StreamIO::write;
	using StreamIO::read;

	Bool    write(int size,const void* d);
	Bool    read (int size,void* d);

   void readString(char stringBuf[256]);
   void writeString(const char *stringBuf);
};

#endif
