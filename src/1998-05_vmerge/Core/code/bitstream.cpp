// The bit stream as the Core library had it in early 1998, written from the
// first Alpha Tech Release's executable (linked Feb 21 1998, Borland C++ 5.02):
// every function below is that binary's byte for byte, in its order, 0x00467824
// to 0x00467b63.  The text starts from the later file's; what the release build
// does not show (asserts, comments) is not here.  VMerge.exe (May 1998) links
// nothing of this file but the first out-of-line copies of StreamIO::write(UInt8)
// and StreamIO::read(UInt8*), which writeString and readString make, in that
// order, right after base.cpp's code (reference/tools/README.md, "VMerge").  By
// July 1998 (the second Alpha Tech Release) the two string functions were
// StreamIO's and this file had the float and vector functions in their place.

#include "types.h"
#include "bitstream.h"

void BitStream::setBuffer(void *bufPtr, int size)
{
   dataPtr = (BYTE *) bufPtr;
   bitNum = 0;
   bufSize = size;
}

BYTE *BitStream::getBytePtr()
{
   return dataPtr + ((bitNum + 7) >> 3);
}

void BitStream::clear()
{
   memset(dataPtr, 0, bufSize);
}

int BitStream::getCurPos()
{
   return bitNum;
}

void BitStream::writeString(const char *string)
{
   int len = strlen(string);
   if(len > 255)
      len = 255;

   write(BYTE(len));
   write(len, string);
}

void BitStream::readString(char buf[256])
{
   BYTE len;
   read(&len);
   read(int(len), buf);
   buf[len] = 0;
}

void BitStream::writeBits(int bitCount, const void *bitPtr)
{
   if(!bitCount)
      return;

   const BYTE *ptr = (BYTE *) bitPtr;
   BYTE *stPtr = dataPtr + (bitNum >> 3);
   BYTE *endPtr = dataPtr + ((bitCount + bitNum - 1) >> 3);

   int upShift = bitNum & 0x7;
   int downShift = 8 - upShift;
   BYTE lastMask = 0xFF >> (7 - ((bitNum + bitCount - 1) & 0x7));
   BYTE startMask = 0xFF >> downShift;

   BYTE curB = *ptr++;
   *stPtr = (curB << upShift) | (*stPtr & startMask);

   stPtr++;
   while(stPtr <= endPtr)
   {
      BYTE nextB = *ptr++;
      *stPtr++ = (curB >> downShift) | (nextB << upShift);
      curB = nextB;
   }
   *endPtr &= lastMask;
   
   bitNum += bitCount;
}

void BitStream::setBit(int bitCount, bool set)
{
   if(set)
      *(dataPtr + (bitCount >> 3)) |= (1 << (bitCount & 0x7));
   else
      *(dataPtr + (bitCount >> 3)) &= ~(1 << (bitCount & 0x7));
}

bool BitStream::testBit(int bitCount)
{
   return (*(dataPtr + (bitCount >> 3)) & (1 << (bitCount & 0x7))) != 0;
}

bool BitStream::writeFlag(bool val)
{
   if(val)
      *(dataPtr + (bitNum >> 3)) |= (1 << (bitNum & 0x7));
   else
      *(dataPtr + (bitNum >> 3)) &= ~(1 << (bitNum & 0x7));
   bitNum++;
   return (val);
}

void BitStream::readBits(int bitCount, void *bitPtr)
{
   if(!bitCount)
      return;
   BYTE *stPtr = dataPtr + (bitNum >> 3);
   int byteCount = (bitCount + 7) >> 3;

   BYTE *ptr = (BYTE *) bitPtr;

   int downShift = bitNum & 0x7;
   int upShift = 8 - downShift;

   BYTE curB = *stPtr;
   while(byteCount--)
   {
      BYTE nextB = *++stPtr;
      *ptr++ = (curB >> downShift) | (nextB << upShift);
      curB = nextB;
   }

   bitNum += bitCount;
}

bool BitStream::readFlag()
{
   int mask = 1 << (bitNum & 0x7);
   bool ret = (*(dataPtr + (bitNum >> 3)) & mask) != 0;
   bitNum++;
   return ret;
}

bool BitStream::read(int size, void *dataPtr)
{
   readBits(size << 3, dataPtr);
   return true;
}

bool BitStream::write(int size, const void *dataPtr)
{
   writeBits(size << 3, dataPtr);
   return true;
}

int BitStream::readInt(int bitCount)
{
   int ret = 0;
   readBits(bitCount, &ret);
   if(bitCount == 32)
      return ret;
   else
      ret &= (1 << bitCount) - 1;
   return ret;
}

void BitStream::writeInt(int val, int bitCount)
{
   writeBits(bitCount, &val);
}
