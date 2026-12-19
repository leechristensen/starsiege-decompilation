// game/code/FearDynamicDataPlugin.cpp lines 615-793, as before the commit "2026-12-03 readObjectFields matches with slot initialised to NULL; OPEN notes"; read by scripts/test_alloc.py (section_wsolve_known)
   DynamicDataBlockClass *recordClass = object->registeredClass;
   if( !recordClass ) return;
   Int32 rank = 0;
   for( ;; )
   {
      Int32 fieldIndex = 0;
      for( ; fieldIndex < recordClass->fieldTableSize; ++fieldIndex )
         if( recordClass->fieldTable[fieldIndex].ranking == rank ) break;
      if( fieldIndex == recordClass->fieldTableSize ) break;
      ++rank;
      switch( recordClass->fieldTable[fieldIndex].type )
      {
         case TypeString:
         case TypeCaseString:
         {
            const char **slot = reinterpret_cast<const char **>( fieldAddress( object, recordClass, fieldIndex ) );
            if( *slot )
            {
               Int32 length = strlen( *slot ) + 1;
               stream.write( 4, &length );   // the length word is a stack temporary, not a register copy
               stream.write( length, *slot );
            }
            else
               stream.write( 4, 0 );        // shipped passes a NULL buffer for the zero length word (see observedBugs)
            break;
         }
         case TypeInt: stream.write( 4, fieldAddress( object, recordClass, fieldIndex ) ); break;             // separate blocks: the shipped jump table has 7 targets
         case TypeFloat: stream.write( 4, fieldAddress( object, recordClass, fieldIndex ) ); break;
         case TypeBool: stream.write( 1, fieldAddress( object, recordClass, fieldIndex ) ); break;
         case TypePoint3F: stream.write( 12, fieldAddress( object, recordClass, fieldIndex ) ); break;
         case TypeColorF: stream.write( 12, fieldAddress( object, recordClass, fieldIndex ) ); break;
      }
   }
}

//@WRITTEN 0x0055378c DynamicDataPlugin::readObjectByName
void DynamicDataPlugin::readObjectByName( FileRStream &stream, const char *name )
{
   DataBlockManager::DataBlockBase *object = gCampaignDataBlocks.findDefinition( name );
   if( !object )
   {
      Console->printf( "Could not locate object: %s", name );
      return;
   }
   readObjectFields( stream, object, false );
}

// OPEN (pass 1, opus): 136/141 of 162 without the stand-in.  ssm alloc --solve: "text must rank below slot: it is 0.30
// too heavy" (text 2.17, slot 1.88, the string arm weighs /7 in the switch): one halved mention of slot in an ownStrings
// arm, or one fewer of text.  Tried (each alone; layout of 162): `if( !ownStrings ) { insert; delete } else *slot = text;`
// 139; the same for the zero-length arm 136; both 134; `if( !length ) { zero } else { .. }` and `length == 0` 127; `else
// if( ownStrings )` chains 141; `char *text` declared in each arm with slot declared at its init 135; `const char *s =
// insert( .. ); delete [] text; *slot = s;` 149 at 488 bytes but by the jump table's alignment only (registers still
// swapped, an extra store), not kept; `*slot = text = new char[1];` 135; `stream.read( length, text = new char[length] )`
// 143 at 500 bytes; climb (readlocal..asgncond) 0 steps.  Left: the form that gives slot its extra use.
// OPEN (pass 2, opus): colouring (model right in all 12): text 2.17 and slot 1.88 conflict, both con 1fc7 (call constraint, demand 3), so the order is by index and text takes EBX first; the original needs slot above text.  The original also copies the inline's result (ECX) into slot (`mov ebx,ecx`), ours computes it in slot's EDI: the inline's result is a temp of its own there.  Not compiled this pass.
// OPEN (pass 3, opus): 136/162 (141).  --flow: same computation.  Tribes has no readObjectFields; its address form
// `(const char **) ( DWORD( object ) + fieldTable[ i ].offset )` (and `(char *) object + ..`) for fieldAddress: the same code;
// with a `Field &fld` reference 136/141 at 492 bytes.  Left as pass 2.
//@WRITTEN 0x005537c8 DynamicDataPlugin::readObjectFields
void DynamicDataPlugin::readObjectFields( StreamIO &stream,
                                          DataBlockManager::DataBlockBase *object,
                                          bool ownStrings )
{
   DynamicDataBlockClass *recordClass = object->registeredClass;
   if( !recordClass ) return;
   object->definitionActive = ownStrings;
   Int32 rank = 0;
   for( ;; )
   {
      Int32 fieldIndex = 0;
      for( ; fieldIndex < recordClass->fieldTableSize; ++fieldIndex )
         if( recordClass->fieldTable[fieldIndex].ranking == rank ) break;
      if( fieldIndex == recordClass->fieldTableSize ) break;
      ++rank;
      switch( recordClass->fieldTable[fieldIndex].type )
      {
         case TypeString:
         case TypeCaseString:
         {
            const char **slot;
            char *text;
            Int32 length;
            stream.read( &length );
            slot = reinterpret_cast<const char **>( fieldAddress( object, recordClass, fieldIndex ) );
            // OPEN (stand-in removed 2026-12-02): `(void) slot;` stood here and gave MATCH: a locator (one more counted use of slot), not source.  Its note: the shipped code mentions slot once more (ssm try); no code.  Without it the original's
                                                               // `mov ebx,ecx` copy is missing: slot is copied from another value (a second local gives 144/162).
                                                               // Ruled out: store orders, !ownStrings first, chained new, C-style casts, inline expanded.
            if( length )
            {
               text = new char[length];
               stream.read( length, text );
               if( ownStrings ) *slot = text;
               else
               {
                  *slot = stringTable.insert( text, false );
                  delete [] text;
               }
            }
            else
            {
               if( ownStrings )
               {
                  text = new char[1];
                  *slot = text;
                  text[0] = 0;
               }
               else *slot = stringTable.insert( "", false );
            }
            break;
         }
         case TypeInt: stream.read( 4, fieldAddress( object, recordClass, fieldIndex ) ); break;
         case TypeFloat: stream.read( 4, fieldAddress( object, recordClass, fieldIndex ) ); break;
         case TypeBool: stream.read( 1, fieldAddress( object, recordClass, fieldIndex ) ); break;
         case TypePoint3F: stream.read( 12, fieldAddress( object, recordClass, fieldIndex ) ); break;
         case TypeColorF: stream.read( 12, fieldAddress( object, recordClass, fieldIndex ) ); break;
      }
   }
}

//@WRITTEN 0x005539b0 DynamicDataPlugin::writeClassType
void DynamicDataPlugin::writeClassType( FileWStream &stream, int type )
{
   Vector<DataBlockManager::Entry> &entries = gCampaignDataBlocks.categories[type];
   stream.write( Int32( ssDynamicClassFileVersion ) );
   stream.write( Int32( type ) );
   stream.write( Int32( entries.size() ) );
   for( Int32 i = 0; i < entries.size(); ++i )
   {
      stream.writeString( entries[i].name );
      writeObjectByName( stream, entries[i].name );
   }
}

//@WRITTEN 0x00553a3c DynamicDataPlugin::readClassType
void DynamicDataPlugin::readClassType( FileRStream &stream )
{
   Int32 version;
   stream.read( &version );
   if( version != ssDynamicClassFileVersion )
   {
      Console->printf( "Stopping dynDataReadClassType: file has invalid version" );
      return;
   }
   Int32 category;
   stream.read( &category );
   DynamicDataBlockClass *recordClass;
   for( recordClass = classes; recordClass; recordClass = recordClass->nextClass )
      if( recordClass->dbmClass == category )
         break;
   if( !recordClass )
   {
      Console->printf( "stopping dynDataReadClassType, unknown type" );
      return;
   }
   Int32 count;
   stream.read( &count );
   for( Int32 i = 0; i < count; ++i )
   {
      char nameBuffer[260];
      stream.readString( nameBuffer );
      const char *name = stringTable.insert( nameBuffer, false );
      DataBlockManager::DataBlockBase *object = gCampaignDataBlocks.findDefinition( name );
      if( object && object->categoryId != category )
      {
         console->printf( "stopping dynDataReadClassType: could not load %s, object of different type already exists", name );
         return;
      }
      if( !object ) gCampaignDataBlocks.addDefinition( name, category, recordClass );
      readObjectByName( stream, name );
   }
}

//@WRITTEN 0x00553b74 DynamicDataPlugin::readDetachedClassRecords
bool DynamicDataPlugin::readDetachedClassRecords(
   StreamIO &stream, Vector<DataBlockManager::DataBlockBase *> &records )
{
   Int32 version;
   stream.read( &version );
