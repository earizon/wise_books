# ADR 3: Concatinating markdowns 

## Summary 3

* In the context of: using markdown as "database format"
* facing: the ever increasing content managed
* we decided for: adding a "payload" extension allowing to split content in 
  different files while still loading them all as a single unit of content.
* to achieve: better maintenaibility of the solution and (much) fewer conflicts
  when working with git in distributed groups.
* accepting: no downsides detected.

## Discussion 3

  Markdown does not offer any solution to concatenate different markdown source
files into a single "big" markdown, but when reading the information it is really
useful to read everything as a "single book".

##  Solution 3

 A "*.payload" extension was added as an "index" of markdown files that must 
be considered a single "document" or book.

## Consequences 3

* The solution works as expected and is completely compatible with standard markdown,
  since this "*.payload" file is just external and ignored by markdown.
* It also can be applied to create "books" from source code in any programming
  language.
* Payload comments allows also to introduce metadata (for example status of the
  full document -OK, WiP; ...-)
* We detected our current solution can be extended to be used as a "documentation"
  protocol (on top of HTTP or other lower level protocols). While the current 
  implementation focus on an HTML client parsing the markdown to HTML and an
  embedded JS engine following some basic rules for topic/subtopics, any other
  client/middleware/backend module can process the document following the same
  rules to extract the content, or cache/transform to some other internal format,
  quite similar to semantic HTML, but with a more human and machine friendly language.
  (no need anymore for "dirty" and complex tagging).
