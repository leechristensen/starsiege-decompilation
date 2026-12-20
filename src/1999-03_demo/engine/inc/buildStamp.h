//----------------------------------------------------------------------------
// The original build stamp.  The original sources used __DATE__/__TIME__; the
// original exe carries the values below (0x007124ac in the demo's image, pushed by
// the Ted About box at 0x0065d4d6).  Spelling them out makes every rebuild
// deterministic and keeps the strings identical to the original data.
//----------------------------------------------------------------------------

#ifndef _BUILDSTAMP_H_
#define _BUILDSTAMP_H_

// The demo's About box strings: tedwindow.cpp was compiled on Mar 26 1999
#define BUILD_STAMP_DATE   "Mar 26 1999"
#define BUILD_STAMP_TIME   "14:17:08"

#endif
