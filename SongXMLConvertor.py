#!/bin/python3
#
################################################################################
#
# SongXMLConvertor.py
#
# Copyright (c) 2026, JL
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
################################################################################


########## Imports ##########

import os
import sys
import xml.etree.ElementTree
import re
from enum import Enum


########## Constants ##########

XML_TAG_SONG                    = "song"
XML_ATTRIBUTE_TITLE             = "title"
XML_ATTRIBUTE_ARTIST            = "artist"
XML_ATTRIBUTE_KEY               = "key"
XML_ATTRIBUTE_TEMPO_BPM         = "tempoBPM"
XML_ATTRIBUTE_TS_BEAT_COUNT     = "tsBeatCount"
XML_ATTRIBUTE_TS_NOTE_DIVISTION = "tsNoteDivision"
XML_ATTRIBUTE_ORIGINAL_ARTIST   = "originalArtist"
XML_ATTRIBUTE_ORIGINAL_KEY      = "originalKey"

XML_TAG_SECTION                 = "section"
XML_ATTRIBUTE_LABEL             = "label"
XML_ATTRIBUTE_TYPE              = "type"
XML_ATTRIBUTE_TYPE_VALUE_VERSE1 = "verse1"
XML_ATTRIBUTE_TYPE_VALUE_VERSE2 = "verse2"
XML_ATTRIBUTE_TYPE_VALUE_VERSE3 = "verse3"
XML_ATTRIBUTE_TYPE_VALUE_VERSE4 = "verse4"
XML_ATTRIBUTE_TYPE_VALUE_VERSE5 = "verse5"
XML_ATTRIBUTE_TYPE_VALUE_CHORUS = "chorus"

XML_ATTRIBUTE_REPEAT_COUNT      = "repeatCount"
XML_ATTRIBUTE_REPEAT_AND_FADE   = "repeatAndFade"

XML_TAG_BAR                     = "bar"
XML_TAG_MEASURE                 = "measure"

XML_ATTRIBUTE_MAIN              = "main"
XML_ATTRIBUTE_OVER              = "over"

HTML_REST                       = "X"

HTML_MAJOR_TRIANGLE             = "&#9651;"
HTML_DIMINISHED_CIRCLE          = "&#x00B0;"
HTML_HALF_DIMINISHED_CIRCLE     = "&#x1D1A9;"

REGEX_MAJOR                     = "(?i:maj)(?i:or)?"
REGEX_MINOR                     = "(?i:min)(?i:or)?"
REGEX_AUGMENTED                 = "(?i:aug)(?i:mented)?"
REGEX_DIMINISHED_CIRCLE         = "(?i:o)"
REGEX_DIMINISHED                = "(?i:dim)(?i:inished)?"
REGEX_POWER                     = "(?i:pow)(?i:er)?"
REGEX_SUS                       = "(?i:sus)"
REGEX_ADD                       = "(?i:add)"
REGEX_DOMINANT                  = "(?i:dom)(?i:inant)?"


########## Enums ##########

########################################
#
# XMLSectionLine
#
########################################
class XMLSectionLine ( Enum ):
    Chords = "chords"
    Lyrics = "lyrics"

    def __init__( self, tag ):
        self.tag = tag


########################################
#
# XML Chord Line Item
#
########################################
class XMLChordLineItem ( Enum ):
    Chord = "chord"
    Rest  = "rest"

    def __init__( self, tag ):
        self.tag = tag


########################################
#
# Note
#
########################################
class Note ( Enum ) :

    #                 Alias  Display HTML
    #                 -----  ---------
    AFlat           = "Ab",  "A&flat;"
    A               = "A",   "A"
    ASharp          = "A#",  "A&sharp;"
    BFlat           = "Bb",  "B&flat;"
    B               = "B",   "B"
    BSharp          = "B#",  "B&sharp;"
    CFlat           = "Cb",  "C&flat;"
    C               = "C",   "C"
    CSharp          = "C#",  "C&sharp;"
    DFlat           = "Db",  "D&flat;"
    D               = "D",   "D"
    DSharp          = "D#",  "D&sharp;"
    EFlat           = "Eb",  "E&flat;"
    E               = "E",   "E"
    ESharp          = "E#",  "E&sharp;"
    FFlat           = "Fb",  "F&flat;"
    F               = "F",   "F"
    FSharp          = "F#",  "F&sharp;"
    GFlat           = "Gb",  "G&flat;"
    G               = "G",   "G"
    GSharp          = "G#",  "G&sharp;"


    def __init__( self, alias, displayHTML ):
        self.alias       = alias
        self.displayHTML = displayHTML


########################################
#
# ChordModifier
#
########################################
class ChordModifier ( Enum ):

    #                         Display HTML                                         Alias regex strings
    #                         ---------------                                      -----------------------------
    Major                   = "",                                                  [ "",       "M",                  REGEX_MAJOR ]
    Minor                   = "m",                                                 [ "m",      "-",                  REGEX_MINOR ]
    Augmented               = "+",                                                 [ "\+",                           REGEX_AUGMENTED ]
    Diminished              = f"<sup>{HTML_DIMINISHED_CIRCLE}</sup>",              [ "o",                            REGEX_DIMINISHED ]

    Power                   = "pow",                                               [                                 REGEX_POWER ]

    Suspended2              = "<sup>sus2</sup>",                                   [                                 f"{REGEX_SUS}2" ]
    Suspended4              = "<sup>sus4</sup>",                                   [                                 f"{REGEX_SUS}4" ]
    Add9                    = "<sup>add9</sup>",                                   [                                 f"{REGEX_ADD}9" ]
    MinorAdd9               = "m<sup>add9</sup>",                                  [                                 f"m{REGEX_ADD}9" ]
    Dominant7Sus4           = "<sup>7sus4</sup>",                                  [                                 f"7{REGEX_SUS}4" ]
    Dominant9Sus4           = "<sup>9sus4</sup>",                                  [                                 f"9{REGEX_SUS}4" ]
    Dominant13Sus4          = "<sup>13sus4</sup>",                                 [                                 f"13{REGEX_SUS}4" ]

    Major6                  = "maj6",                                              [ "6",                            f"{REGEX_MAJOR}6" ]
    Minor6                  = "min6",                                              [ "m6",                           f"{REGEX_MINOR}6" ]
    Major6_9                = "maj6/9",                                            [                                 f"{REGEX_MAJOR}6/9" ]

    Major7                  = f"{HTML_MAJOR_TRIANGLE}<sup>7</sup>",                [ "M7",                           f"{REGEX_MAJOR}7" ]
    Minor7                  = "m<sup>7</sup>",                                     [ "m7",     "-7",                 f"{REGEX_MINOR}7" ]
    Dominant7               = "<sup>7</sup>",                                      [ "7",                            f"{REGEX_DOMINANT}7" ]
    Minor_Major7            = f"m<sup>{HTML_MAJOR_TRIANGLE}7</sup>",               [ "mM7",    "-M7"    "m#7",       f"{REGEX_MINOR}{REGEX_MAJOR}7" ]
    HalfDiminished          = f"<sup>{HTML_HALF_DIMINISHED_CIRCLE}</sup>",         [ "07",     "0" ]
    Diminished7             = f"<sup>{HTML_DIMINISHED_CIRCLE}7</sup>",             [                                 f"{REGEX_DIMINISHED_CIRCLE}7",  f"{REGEX_DIMINISHED}7" ]
    Augmented7              = "+<sup>7</sup>",                                     [ "\+7",                          f"{REGEX_AUGMENTED}7" ]
    AugmentedMajor7         = f"+<sup>{HTML_MAJOR_TRIANGLE}7</sup>",               [ "\+M7",                         f"{REGEX_AUGMENTED}{REGEX_MAJOR}7" ]
    Dominant7Flat5          = "<sup>7&flat;5</sup>",                               [ "7b5",                          f"7{REGEX_DIMINISHED}5" ]

    Major9                  = f"<sup>{HTML_MAJOR_TRIANGLE}9</sup>",                [ "M9",                           f"{REGEX_MAJOR}9" ]
    Minor9                  = "m<sup>9</sup>",                                     [ "m9",     "-9",                 f"{REGEX_MINOR}9" ]
    Dominant9               = "<sup>9</sup>",                                      [ "9",                            f"{REGEX_DOMINANT}9" ]
    DominantMinor9          = "<sup>7&flat;9</sup>",                               [ "7b9",                          f"{REGEX_DOMINANT}${REGEX_MINOR}9" ]
    Major_Minor9            = f"m<sup>{HTML_MAJOR_TRIANGLE}9</sup>",               [ "mM9",    "-M9",                f"{REGEX_MINOR}{REGEX_MAJOR}9" ]
    AugmentedMajor9         = f"+<sup>{HTML_MAJOR_TRIANGLE}9</sup>",               [ "\+M9",                         f"{REGEX_AUGMENTED}{REGEX_MAJOR}9" ]
    AugmentedDominant9      = f"+<sup>9</sup>",                                    [ "\+9",    "9#5",                f"{REGEX_AUGMENTED}9", f"{REGEX_AUGMENTED}{REGEX_DOMINANT}9" ]
    HalfDiminished9         = f"<sup>${HTML_HALF_DIMINISHED_CIRCLE}9</sup>",       [ "09" ]
    HalfDiminishedMinor9    = f"<sup>{HTML_HALF_DIMINISHED_CIRCLE}&flat;9</sup>",  [ "0b9" ]
    Diminished9             = f"<sup>{HTML_DIMINISHED_CIRCLE}9</sup>",             [ "o9",                           f"{REGEX_DIMINISHED}9" ]
    DiminishedMinor9        = f"<sup>{HTML_DIMINISHED_CIRCLE}&flat;9</sup>",       [ "0b9",                          f"{REGEX_DIMINISHED}b9", f"{REGEX_DIMINISHED}{REGEX_MINOR}" ]

    Major11                 = f"<sup>{HTML_MAJOR_TRIANGLE}11</sup>",               [ "M11",                          f"{REGEX_MAJOR}11" ]
    Minor11                 = "m<sup>11</sup>",                                    [ "m11",    "-11",                f"{REGEX_MINOR}11" ]
    Dominant11              = "<sup>11</sup>",                                     [ "11",                           f"{REGEX_DOMINANT}11" ]
    Minor_Major11           = f"m<sup>{HTML_MAJOR_TRIANGLE}11</sup>",              [ "mM11",   "-M11",  "m#11",      f"{REGEX_MINOR}{REGEX_MAJOR}11" ]
    AugmentedMajor11        = f"+<sup>{HTML_MAJOR_TRIANGLE}11</sup>",              [ "\+M11",                        f"{REGEX_AUGMENTED}{REGEX_MAJOR}11" ]
    AugmentedDominant11     = f"+<sup>11</sup>",                                   [ "\+11",   "11#5",               f"{REGEX_AUGMENTED}11", f"{REGEX_AUGMENTED}{REGEX_DOMINANT}11" ]
    HalfDiminished11        = f"<sup>${HTML_HALF_DIMINISHED_CIRCLE}11</sup>",      [ "011" ]
    Diminished11            = f"<sup>{HTML_DIMINISHED_CIRCLE}11</sup>",            [ "o11",                          f"{REGEX_DIMINISHED}11" ]

    Major13                 = f"<sup>{HTML_MAJOR_TRIANGLE}13</sup>",               [ "M13",                          f"{REGEX_MAJOR}13" ]
    Minor13                 = "m<sup>13</sup>",                                    [ "m13",    "-13",                f"{REGEX_MINOR}13" ]
    Dominant13              = "<sup>13</sup>",                                     [ "13",                           f"{REGEX_DOMINANT}13" ]
    Minor_Major13           = f"m<sup>{HTML_MAJOR_TRIANGLE}13</sup>",              [ "mM13",   "-M13",  "m#13",      f"{REGEX_MINOR}{REGEX_MAJOR}11" ]
    AugmentedMajor13        = f"+<sup>{HTML_MAJOR_TRIANGLE}13</sup>",              [ "\+M13",                        f"{REGEX_AUGMENTED}{REGEX_MAJOR}13" ]
    HalfDiminished13        = f"<sup>${HTML_HALF_DIMINISHED_CIRCLE}13</sup>",      [ "013" ]

    Dominant7Sharp11        = f"<sup>7&sharp;11</sup>",                            [ "7#11",                         f"{REGEX_DOMINANT}7#11" ]
    Dominant7Sharp9         = f"<sup>7&sharp;9</sup>",                             [ "7#9",                          f"{REGEX_DOMINANT}7#9" ]
    Dominant7Flat13         = f"<sup>7&flat;13</sup>",                             [ "7b13",                         f"{REGEX_DOMINANT}7b13" ]
    Dominant9Flat5          = f"<sup>9&flat;5</sup>",                              [ "9b5",                          f"{REGEX_DOMINANT}9b5" ]
    Dominant7Flat9Sharp13   = f"<sup>7&flat;9&sharp;13</sup>",                     [ "7b9#13",                       f"{REGEX_DOMINANT}b9#13" ]
    Dominant7Sharp9Sharp13  = f"<sup>7&sharp;9&sharp;13</sup>",                    [ "7#9#13",                       f"{REGEX_DOMINANT}#9#13" ]
    Dominant7Flat5Sharp9    = f"<sup>7&flat;5&sharp;9</sup>",                      [ "7b5#0",                        f"{REGEX_DOMINANT}b5#9" ]


    def __init__( self, displayHTML, aliasRegexList ):
        self.displayHTML    = displayHTML
        self.aliasRegexList = aliasRegexList


########## Functions ##########

########################################
#
# loadSongXML()
#
# Loads the Song XML from a file and parses it. Returns
# an element tree.
#
########################################
def loadSongXML( songXMLFilePath ) -> xml.etree.ElementTree:

    # Try to open the file

    with open( songXMLFilePath, 'rb') as songXMLFile:

        songElementTree = xml.etree.ElementTree.parse( songXMLFile )

        return ( songElementTree )


########################################
#
# requiredAttribute()
#
# Returns a named attribute value from the root
# node of an element tree. Raises an error if
# the named attribute does not appear in the node.
#
########################################
def requiredAttribute( elementTree, attribute ):

    if ( attribute in elementTree.attrib ):
        return ( elementTree.attrib[ attribute ] )

    raise ValueError( f"Element \"{elementTree.tag}\" must contain attribute \"{attribute}\"" )


########################################
#
# optionalAttribute()
#
########################################
def optionalAttribute( elementTree, attribute ):

    if ( attribute in elementTree.attrib ):
        return ( elementTree.attrib[ attribute ] )

    return ( None )


########################################
#
# displayHTMLTitle()
#
########################################
def displayHTMLTitle( songElementRoot ):

    title  = requiredAttribute( songElementRoot, XML_ATTRIBUTE_TITLE )
    artist = requiredAttribute( songElementRoot, XML_ATTRIBUTE_ARTIST )

    print ( f"<title>{title} – {artist}</title>" )


########################################
#
# displaySongHeader()
#
########################################
def displaySongHeader( songElementRoot ):

    title          = requiredAttribute( songElementRoot, XML_ATTRIBUTE_TITLE )
    artist         = requiredAttribute( songElementRoot, XML_ATTRIBUTE_ARTIST )
    key            = requiredAttribute( songElementRoot, XML_ATTRIBUTE_KEY )
    tempoBPM       = requiredAttribute( songElementRoot, XML_ATTRIBUTE_TEMPO_BPM )
    tsBeatCount    = requiredAttribute( songElementRoot, XML_ATTRIBUTE_TS_BEAT_COUNT )
    tsNoteDivision = requiredAttribute( songElementRoot, XML_ATTRIBUTE_TS_NOTE_DIVISTION )
    originalArtist = optionalAttribute( songElementRoot, XML_ATTRIBUTE_ORIGINAL_ARTIST )
    originalKey    = optionalAttribute( songElementRoot, XML_ATTRIBUTE_ORIGINAL_KEY )

    print ( f"""<!-- Header -->

<div class="header">
  <div class="key">{key}</div>
  <div class="time-signature">
    <div class="ts-numerator">{tsBeatCount}</div>
    <div class="ts-denominator">{tsNoteDivision}</div>
  </div>
  <div class="tempo"><span class="crotchet">&#x1D15F;</span> = {tempoBPM} BPM</div>
  <div class="titleArtist">
    <div class="title">{title}</div>
    <div class="artist">{artist}</div>
  </div>
""" )

    if originalArtist is not None and originalArtist != "":
        print ( f"  <div class=\"notes\">Original Artist : {originalArtist}</div>" )

    if originalKey is not None and originalKey != "":
        print ( f"  <div class=\"notes\">Original Key : {originalKey}</div>" )

    print ( "</div>\n\n" )


########################################
#
# displayHTMLFromChordAlias()
#
# Returns the display HTML for a chord that
# corresponds to the supplied string alias.
#
########################################
def displayHTMLFromChordAlias( chordAlias ):

    # Check for a rest
    if ( chordAlias.lower() == HTML_REST.lower() ):
        return ( HTML_REST )


    # Go through all the notes, and find the longest alias.

    foundNote = None

    for candidateNote in Note:

        if ( chordAlias.lower().startswith( candidateNote.alias.lower() ) and ( foundNote is None or ( len( candidateNote.alias ) > len( foundNote.alias ) ) ) ):

            foundNote = candidateNote

            if len( foundNote.alias ) == 2:
                break;


    if ( foundNote is None ):

        raise ValueError( f"Unknown chord : {chordAlias}" )


    # If the note is all there is - return the display HTML immediately

    if len( foundNote.alias ) == len( chordAlias ):
        return ( foundNote.displayHTML )


    # Try and find a matching chord modifier

    soughtChordModifierAlias      = chordAlias[ len( foundNote.alias ) : ]
    foundChordModifierDisplayHTML = None

    for candidateChordModifier in ChordModifier:

        for candidateChordModifierAliasRegex in candidateChordModifier.aliasRegexList:

            # This is quite slow - compiling every alias regex and then testing the match; but given that we aren't too bothered about the performance,
            # this is a limitation that we are happy to live with. If we needed a very high rate for matching chords, we'd do it a better way.

            parser = re.compile( f"^{candidateChordModifierAliasRegex}$" )  # Make sure we always match the whole string
            match  = parser.match( soughtChordModifierAlias )

            if match is not None:

                foundChordModifierDisplayHTML = candidateChordModifier.displayHTML


            if foundChordModifierDisplayHTML is None:
                continue
            else:
                break


        if foundChordModifierDisplayHTML is None:
            continue
        else:
            break


    # Check if we found a matching alias

    if foundChordModifierDisplayHTML is not None:

        return ( f"{foundNote.displayHTML}{foundChordModifierDisplayHTML}" )


    return ( f"<span style=\"color:red\">{chordAlias}</span>" )


########################################
#
# displayBar()
#
########################################
def displayBar( barElementTree ):

    print ( "      <span class=\"chord-item\">", end = "" )


    # Start the chord. If the bar contains more than one chord, make it also a split chord.

    if ( len( barElementTree ) > 1 ):
        splitChordSuffix = " split-chord"
    else:
        splitChordSuffix = ""

    print( f"<span class=\"chord{splitChordSuffix}\">", end = "" )



    # Go through the chords in this bar

    chordItemPrefix = ""

    for chordElementTree in barElementTree:

        tag = chordElementTree.tag


        # Match the tag

        match tag:

            case XMLChordLineItem.Chord.tag:

              chord     = optionalAttribute( chordElementTree, XML_ATTRIBUTE_MAIN ) or chordElementTree.text
              chordOver = optionalAttribute( chordElementTree, XML_ATTRIBUTE_OVER )

              if chordOver is not None:
                  chordOverSuffix = f"/{chordOver}"
              else:
                  chordOverSuffix = ""

              displayHTML = chordItemPrefix + displayHTMLFromChordAlias( chord ) + chordOverSuffix

            case XMLChordLineItem.Rest.tag:

              displayHTML = HTML_REST

            case _:

                raise ValueError( f"A {XML_TAG_BAR} or {XML_TAG_MEASURE} element can only contain {XMLChordLineItem.Chord.tag} or {XMLChordLineItem.Rest.tag} elements, not {tag}" )


        # Display the item (chord or rest)
        print ( displayHTML, sep = "", end = "" )


        chordItemPrefix = "&emsp;"


    print( "</span>", end = "" )

    print ( "</span>" )


########################################
#
# displaySection()
#
########################################
def displaySection( sectionElementTree ):

    # Get the label and optional type. If the type is not defined, derive it from the
    # label.

    label = requiredAttribute( sectionElementTree, XML_ATTRIBUTE_LABEL )
    type  = optionalAttribute( sectionElementTree, XML_ATTRIBUTE_TYPE )

    if ( type is None ):

      match ( label.lower() ):

        case s if s.startswith( "chorus" ):

          type = XML_ATTRIBUTE_TYPE_VALUE_CHORUS

        case "verse1" | "verse 1":

          type = XML_ATTRIBUTE_TYPE_VALUE_VERSE1

        case "verse2" | "verse 2":

          type = XML_ATTRIBUTE_TYPE_VALUE_VERSE2

        case "verse3" | "verse 3":

          type = XML_ATTRIBUTE_TYPE_VALUE_VERSE3

        case "verse4" | "verse 4":

          type = XML_ATTRIBUTE_TYPE_VALUE_VERSE4

        case _:

          type = ""


    # Display the start of the section

    print ( f"""<!-- Section : {label} -->

<div class="section">
""" )


    # Go through every child element and see what type of line it is

    for sectionLineElementTree in sectionElementTree:


        # Set the DIV class suffix for any label

        if ( type != "" ):
            labelSuffix = f"-{type}"
        else:
            labelSuffix = ""


        match ( sectionLineElementTree.tag ):

            case XMLSectionLine.Chords.tag:

                # Start the line
                print ( "  <div class=\"section-mixed-line\">" )

                if ( label != "" ):
                    print ( f"    <div class=\"section-label{labelSuffix}\">{label}</div>" )


                # Check if we need to repeat the chords:
                #   0   = repeat indefinitely (usually repeat and fade)
                #   1   = play onece (i.e. not repeated)
                #   > 1 = show repeat symbols

                repeatCount = 1

                if XML_ATTRIBUTE_REPEAT_COUNT in sectionLineElementTree.attrib and int( sectionLineElementTree.attrib[ XML_ATTRIBUTE_REPEAT_COUNT ] ) > 1:

                    repeatCount = int( sectionLineElementTree.attrib[ XML_ATTRIBUTE_REPEAT_COUNT ] )

                else:

                    if optionalAttribute( sectionLineElementTree, XML_ATTRIBUTE_REPEAT_AND_FADE ) is not None:
                        repeatCount = 0


                if repeatCount != 1:
                   print ( "    <div class=\"repeat-container-start repeat-start\"><div class=\"repeat-line repeat-thick\"></div><div class=\"repeat-line repeat-thin\"></div><div class=\"repeat-dots\"><div class=\"repeat-dot\"></div><div class=\"repeat-dot\"></div></div></div>" )


                # Start the chord block
                print( "    <div class=\"chord-block\">" )


                # Go through every bar (or measure) in the chord line

                for barElementTree in sectionLineElementTree:

                    # Verify the tag
                    if ( barElementTree.tag != XML_TAG_BAR and barElementTree.tag != XML_TAG_MEASURE ):
                      raise ValueError( f"A {XMLSectionLine.Chords.tag} element can only contain {XML_TAG_BAR} or {XML_TAG_MEASURE} elements, not {barElementTree.tag}" )

                    displayBar( barElementTree )


                # End the chord block
                print( "    </div>" )


                # Check if we need to end the repeat section

                if repeatCount != 1:

                    print ( "    <div class=\"repeat-container-end repeat-start\"><div class=\"repeat-dots\"><div class=\"repeat-dot\"></div><div class=\"repeat-dot\"></div></div><div class=\"repeat-line repeat-thin\"></div><div class=\"repeat-line repeat-thick\"></div></div>" )

                    if repeatCount > 1:
                        repeatHTML = f"x{repeatCount}"
                    else:
                        repeatHTML = "&#8230;"

                    print ( f"    <div class=\"repeat-count\">{repeatHTML}</div>" )


                # End the line
                print ( "  </div>\n" )


            case XMLSectionLine.Lyrics.tag:

                if ( label != "" ):
                  print ( f"  <div class=\"section-mixed-line\"><div class=\"section-label{labelSuffix}\">{label}</div><div class=\"lyrics\">{sectionLineElementTree.text}</div></div>\n" )
                else:
                  print ( f"  <div class=\"section-lyric-line\"><div class=\"lyrics\">{sectionLineElementTree.text}</div></div>" )

            case _:

                raise ValueError( f"Invalid line type in section \"{label}\" : \"{sectionLineElementTree.tag}\"" )


        # Clear any label and type so it only appears on the first line

        label = ""
        type  = ""


    # Display the end of the section

    print ( """
</div>

""" )


    return


########################################
#
# displayHTML()
#
########################################
def displayHTML( songElementTree ) -> int:


    # Get the root element of the song, and verify that it is correct

    songRootElement = songElementTree.getroot()

    if ( songRootElement.tag != "song" ):

        print ( f"Song XML must start with a \"{XML_TAG_SONG}\" element, not \"{songRootElement.tag}\"" )

        return ( -1 )


    # Display the start of the HTMl output

    print ( HTML_OUTPUT_1 )


    # Display the HTML title

    displayHTMLTitle( songRootElement )


    # Display the middle HTMl output

    print ( HTML_OUTPUT_2 )


    # Display the song chart header

    displaySongHeader( songRootElement )


    # Display the sections

    for sectionElementTree in songRootElement:

        if ( sectionElementTree.tag != XML_TAG_SECTION ):
          raise ValueError( f"Invalid element in song : \"{sectionElementTree.tag}\"" )

        displaySection( sectionElementTree )


    # Display the end of the HTML output

    print ( HTML_OUTPUT_3 )


    return 0


########################################
#
# main()
#
########################################
def main() -> int:

    # Check the number of parameters

    if len( sys.argv ) != 2:
        print ( f"Usage: {os.path.basename( sys.argv[0] )} <song-xml-file>" )
        return -1


    # Load and parse the Song XML

    songElementTree = loadSongXML( sys.argv[ 1 ] )


    # Display the song as HTML

    return ( displayHTML( songElementTree ) )


########## HTML Output 1 ##########

HTML_OUTPUT_1 = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
"""


########## HTML Output 2 ##########

HTML_OUTPUT_2 ="""<style>

  @page {
    size: A4;
    margin: 20mm;
  }

  :root {

    --font-size-small: 10pt;
    --font-size-medium: 12pt;
    --font-size-large: 14pt;
    --font-size-xlarge: 16pt;
    --font-size-xxlarge: 20pt;

    --colour-section-label: #dd00dd;
    --colour-section-label-verse1: #ff0000;
    --colour-section-label-verse2: #ffa500;
    --colour-section-label-verse3: #ffff00;
    --colour-section-label-verse4: #ff0000;
    --colour-section-label-verse5: #ffa500;
    --colour-section-label-chorus: #00ff00;

    --colour-chord: #6666ff;
    --colour-unknown-chord: #ff3333;
  }

  .a4 @page {
    size: A4;
    margin: 20mm;
  }*/

  .letter @page {
    size: letter;
    margin: 1in;
  }

  .container {
    width: 100%;
    max-width: 100%;
    padding: 10mm;
  }


  body {
    font-family: Helvetica, Arial, sans-serif;
    font-size: var( --font-size-medium );
    color: #000;
  }


  /* =========================
     HEADER
     ========================= */

  .header {
    display: grid;
    grid-template-columns: auto auto auto 1fr auto;
    align-items: center;
    column-gap: 1em;
    margin-bottom: 2em;
  }

  .key {
    width: 10mm;
    height: 10mm;
    border: 2px solid black;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: var( --font-size-large );
    font-weight: bold;
  }

  .time-signature {
    display: inline-flex;
    flex-direction: column;
    text-align: center;
    font-family: "MaestroTimes", "Times New Roman", serif;
    font-size: var( --font-size-xxlarge );
    font-weight: bold;
  }

  .ts-numerator {
    display: block;
    font-size: var( --font-size-xxlarge );
    font-weight: bold;
  }

  .ts-denominator {
    display: block;
    font-size: var( --font-size-xxlarge );
    font-weight: bold;
    margin-top: -5px;
  }

  .tempo {
    color: #444;
    font-size: var( --font-size-medium );
  }

  .crotchet {
    font-size: var( --font-size-xxlarge );
  }

  .titleArtist {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  .title {
    text-align: center;
    font-size: var( --font-size-xxlarge );
    font-weight: bold;
  }

  .artist {
    text-align: center;
    font-size: var( --font-size-xlarge );
    color: #444;
  }

  .notes {
    text-align: right;
    font-size: var( --font-size-medium );
    color: #666;
  }


  /* =========================
     SECTIONS
     ========================= */

  .section {
    padding-top: 2mm;
    padding-bottom: 2mm;
    border-bottom: 1px solid #ddd;
  }

  .section-label {
    display: inline-block;
    padding: 0.3em 0.8em;
    background-color: var( --colour-section-label );
    color: white;
    border-radius: 0.6em;
    font-weight: bold;
    text-transform: uppercase;
  }

  .section-label-verse1 {
    display: inline-block;
    padding: 0.3em 0.8em;
    background-color: var( --colour-section-label-verse1 );
    color: white;
    border-radius: 0.6em;
    font-weight: bold;
    text-transform: uppercase;
  }

  .section-label-verse2 {
    display: inline-block;
    padding: 0.3em 0.8em;
    background-color: var( --colour-section-label-verse2 );
    color: white;
    border-radius: 0.6em;
    font-weight: bold;
    text-transform: uppercase;
  }

  .section-label-verse3 {
    display: inline-block;
    padding: 0.3em 0.8em;
    background-color: var( --colour-section-label-verse3 );
    color: white;
    border-radius: 0.6em;
    font-weight: bold;
    text-transform: uppercase;
  }

  .section-label-verse4 {
    display: inline-block;
    padding: 0.3em 0.8em;
    background-color: var( --colour-section-label-verse4 );
    color: white;
    border-radius: 0.6em;
    font-weight: bold;
    text-transform: uppercase;
  }

  .section-label-verse5 {
    display: inline-block;
    padding: 0.3em 0.8em;
    background-color: var( --colour-section-label-verse5 );
    color: white;
    border-radius: 0.6em;
    font-weight: bold;
    text-transform: uppercase;
  }

  .section-label-chorus {
    display: inline-block;
    padding: 0.3em 0.8em;
    background-color: var( --colour-section-label-chorus );
    color: white;
    border-radius: 0.6em;
    font-weight: bold;
    text-transform: uppercase;
  }


  .section-mixed-line {
    position: relative;
    display: flex;
    width: 100%;
    height: 16mm;
    align-items: center;
  }

  .section-lyric-line {
    position: relative;
    display: flex;
    width: 100%;
    height: 8mm;
    align-items: center;
  }


  .chord-block {
    position: absolute;
    left: 54mm;
    width: 150mm;
    font-size: var( --font-size-medium );
    color: var( --colour-chord );
    font-weight: bold;
    display: flex;
    flex-wrap: none;
    justify-content: flex-start;
  }

  .chord-item {
    display: inline-block;
    flex: 1 1 20%;
    max-width: 40mm;
    flex-direction: row;
    text-align: left;
  }

  .lyrics {
    position: absolute;
    left: 50mm;
    white-space: pre;
    font-size: var( --font-size-medium );
  }

  .chord-diamond-container {
    display: inline-block;
    width: 14mm;
    height: 14mm;
    border: 3px solid var( --colour-chord );
    transform: rotate(45deg);
  }

  .chord-diamond-content {
    display: inline-block;
    width: 100%;
    height: 100%;
    text-align: center;
    font-size: var( --font-size-xxlarge );
    font-weight: bold;
    color: var( --colour-chord );
    flex-shrink: 1; /* Allow items to shrink if there is not enough space */
    white-space: nowrap; /* Prevent text from wrapping within the span */
    transform: rotate(-45deg);
  }

  .chord {
    display: inline-block;
    min-width: 2em;
    text-align: center;
    font-size: var( --font-size-xxlarge );
    font-weight: bold;
    color: var( --colour-chord );
    flex-shrink: 1; /* Allow items to shrink if there is not enough space */
    white-space: nowrap; /* Prevent text from wrapping within the span */
  }

  .split-chord {
    border-bottom: 1mm solid var( --colour-chord );
  }

  .chord.triangle {
    width: 0;
    height: 0;
    border-left: 0.8em solid transparent;
    border-right: 0.8em solid transparent;
    border-top: 1.2em solid #1f4fd8;
    position: relative;
  }

  .chord.triangle span {
    position: absolute;
    top: -1.05em;
    left: -0.55em;
    font-size: var( --font-size-small );
    color: white;
  }

  .repeat-container-start {
    position: absolute;
    left: 40mm;
    display: flex;
    align-items: center;
  }

  .repeat-container-end {
    position: absolute;
    left: 210mm;
    display: flex;
    align-items: center;
  }

  .repeat-line {
    height: 40px;
    margin: 0 2px;
  }

  .repeat-thick {
    width: 4px;
    background-color: black;
  }

  .repeat-thin {
    width: 2px;
    background-color: black;
  }

  .repeat-start {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
    height: 80px; /* Adjust the container height for better spacing */
  }

  .repeat-dots {
    margin: 2px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    height: 20px;
  }

  .repeat-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background-color: black;
      margin: 3px 0; /* Vertical spacing for dots */
    }

  .repeat-end {
    flex-direction: column-reverse;
    align-items: center;
    justify-content: space-between;
    height: 80px;
  }

  .repeat-count {
    position: absolute;
    left: 220mm;
    align-items: center;
    font-size: 16pt;
  }

  @media print {

    .section-label {
      background-color: #CC00CC !important; /* Force the background color to print */
      color: white !important; /* Ensure the text color stays white */
      -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
      print-color-adjust: exact; /* Standard property */
    }

    .section-label-verse1 {
        color: white !important; /* Ensure the text color stays white */
        background-color: var( --colour-section-label-verse1 ) !important;
        -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
        print-color-adjust: exact; /* Standard property */
    }

    .section-label-verse2 {
        color: white !important; /* Ensure the text color stays white */
        background-color: var( --colour-section-label-verse2 ) !important;
        -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
        print-color-adjust: exact; /* Standard property */
    }

    .section-label-verse3 {
        color: white !important; /* Ensure the text color stays white */
        background-color: var( --colour-section-label-verse3 ) !important;
        -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
        print-color-adjust: exact; /* Standard property */
    }

    .section-label-verse4 {
        color: white !important; /* Ensure the text color stays white */
        background-color: var( --colour-section-label-verse4 ) !important;
        -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
        print-color-adjust: exact; /* Standard property */
    }

    .section-label-verse5 {
        color: white !important; /* Ensure the text color stays white */
        background-color: var( --colour-section-label-verse5 ) !important;
        -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
        print-color-adjust: exact; /* Standard property */
    }

    .section-label-chorus {
        color: white !important; /* Ensure the text color stays white */
        background-color: var( --colour-section-label-chorus ) !important;
        -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
        print-color-adjust: exact; /* Standard property */
    }

    .repeat-thick {
      background-color: black !important;
      -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
      print-color-adjust: exact; /* Standard property */
    }

    .repeat-thin {
      background-color: black !important;
      -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
      print-color-adjust: exact; /* Standard property */
    }

    .repeat-dot {
      background-color: black !important;
      -webkit-print-color-adjust: exact; /* Chrome/Safari-specific property */
      print-color-adjust: exact; /* Standard property */
    }

  }

</style>


</head>

<body>

"""


########## HTML Output 3 ##########

HTML_OUTPUT_3 = """<!-- JavaScript -->

<script>

function setPageSizeBasedOnRegion() {

  const userRegion = navigator.language || navigator.userLanguage;

  if ( userRegion === 'en-US' ) {

    // US region, use Letter
    document.body.classList.add('letter');
    document.body.classList.remove('a4');

  } else {

    // Other regions (A4 default)
    document.body.classList.add('a4');
    document.body.classList.remove('letter');
  }
}

function onPageLoaded() {

  setPageSizeBasedOnRegion();
}


window.onload = onPageLoaded;

</script>


</body>
</html>

"""


########## Top-level ##########

if __name__ == '__main__':
    sys.exit( main() )
