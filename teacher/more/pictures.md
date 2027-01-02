# Pictures

*When seeing it is easier than reading it: a map, a diagram, a graph, a painting, a part of a machine.*

**In one line:** one picture that shows the idea, kept in the course, that you have looked at yourself.

**Do**
- Draw it yourself when it's simple: a small `.svg` file with a few shapes and words. You decide exactly what it shows.
- Otherwise find one: Wikimedia Commons, official sites (Survey of India, NASA, museums). Check its licence and name the maker.
- Look at it before you use it. Right place, right labels, readable when it's small?
- Ask about it: "Which river is number 3?"

**Don't**
- Decorate. Would the part be just as clear without it? Leave it out.
- Use one you can't see or read about in detail. Then draw a simple one, or say it in words.
- Trust a map or a chart without a date and a source.

**Done when:** the line it prints is in the lesson, and the text says what to look at.

```
./labctl picture <link to the picture itself, or your file> --shows "The Ganga and its main tributaries" --credit "Map: <name>, CC BY-SA 4.0"
```
It saves the picture in the course's `pictures/` and prints one line. Put that on a line of its own in the text or in a question. It stays on their computer. Dark and light pages both exist: give an `.svg` a white background.
