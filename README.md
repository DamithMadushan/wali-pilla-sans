# වැලි පිල්ල · Wali Pilla Sans

A Sinhala font with rounded, even strokes, for headings, signs and short texts.

**වැලි පිල්ල** (*wali pilla*) is the sand board on which Sri Lankan children used to write their first letters: a black
board covered with fine sand, and a finger for a pen. The letters of this font are drawn the same way, with one line of
even width.

![The name of the font drawn in a sand board, with a proverb and some letters](docs/sample.jpg)

This is an early version (0.3). Please try it before you use it for something important.

## What it covers

- All 18 vowels and 41 consonants of everyday Sinhala, with all vowel signs, ං and ඃ
- Rakaransaya, yansaya, repaya and the common joined letters, such as ක්‍ෂ, න්‍ද and ද්‍ධ
- The punctuation mark ෴
- A to Z, a to z, 0 to 9 and common punctuation in the same style

## What it leaves out

- The old Sinhala numerals
- Latin letters with accents, and all other scripts
- Other weights: there is only Regular
- Kerning (spacing for single letter pairs) and hinting (sharper small text on some screens)

## Install it

Download [`fonts/WaliPillaSans-Regular.ttf`](fonts/WaliPillaSans-Regular.ttf).

- **Windows:** open the file and press **Install**. Then choose *Wali Pilla Sans* in your program.
- **Android:** Android has no common way to add a font to the whole phone. Some apps and some phone makers let you add a
  TTF file. In your own app, put the file into its fonts folder.
- **Web page:** put the file beside your page and add this to its CSS:

```css
@font-face {
  font-family: "Wali Pilla Sans";
  src: url("WaliPillaSans-Regular.ttf") format("truetype");
}
h1 { font-family: "Wali Pilla Sans", sans-serif; }
```

To check it, paste [the test text](sources/test-text.txt) into your program. It should look like
[this picture](docs/test-text.png).

## Report a wrong letter

Every letter has a number in these charts:

- [Letters, signs, digits and punctuation: 1 to 223](docs/letters-1.png)
- [Each consonant with its signs: 224 to 534](docs/letters-2.png)

Open an issue with the number and a few words about what is wrong. If a word looks wrong only in one program, please add
the word, the name of the program and a picture.

## Build it

You need Python 3 (made with 3.13).

```sh
pip install -r sources/requirements.txt
python3 sources/build.py    # makes fonts/WaliPillaSans-Regular.ttf
python3 sources/check.py    # looks for missing, unjoined or touching letters in the test text
python3 sources/chart.py    # makes the charts and the test picture
python3 sources/sample.py   # makes the sample picture
```

The Sinhala letters are in `sources/letters.py` and the Latin ones in `sources/latin.py`. Each letter is a short list of
pen strokes, so a small change needs only a few numbers.

## How it was made

The letters were drawn from scratch as pen strokes in code, with the help of Claude, an AI model. Pictures of published
fonts were looked at only to see which strokes a letter has. No outlines, tables or spacing data come from another font.

The font was tested with HarfBuzz, the text engine in Android and in many browsers, and in LibreOffice. It has not been
tested in Windows or on a phone yet, and people who read Sinhala still need to check it letter by letter.

## Licence

[MIT](LICENSE). Copyright (c) 2026 Damith Madushan.
