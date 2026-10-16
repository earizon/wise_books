# ADR 2: Content classification

## Summary 2

* In the context of: keeping notes ordered and being able to browse based on "cross-cutting" concerns.
* facing: that standard markdown do not provide a direct solution
* we decided for: adding a **minimal** markdown extension providing the posibility to classify 
  content by topics and subtopics ("coordinates and sub-coordinates").
* to achieve: the possiblity to browse and classify content in orthogonal "subsets".
* accepting: a minimal non-standard extension to the markdown format.

## Discussion 2

* Human memory is finity. Many times we take notes "by intuition", without enough 
  time to check whether similar content was already in place or the was something
  related ... also
* notes must be arbitrarely ordered. Most of the times from "simple content" to
  advanced topics. This is how text-books works  but ... throughout the years
  we will need to work of the content by different cross-cutting concerns
  * document or project management related:
    * What's new/old, what's pending.
    * What client and/or project some document relates to.
    * What is the cost implication of some solution/s given in the document.
    * Calendar related.
  * Industry related:
    * What sections of a given document/s apply to a given industry/sector.
  * Technology/area-of-expertise related:
    * What sections of a given document/s require or apply to some type of
      technology or area of expertise.
  * ...
  
  
##  Solution 3

 A simple "tagging" extension in markdown allows to mark content into 
[[ $topic1.subtopicA, $topic2.subtopicB,...]  with paragraph granularity.

## Consequences 3

* The system works as expected and allows to navigate content in "cross-cutting" 
  concerns "paths".
* Unfortunatelly creating the correct classification of topics/subtopics ("taxonomy")
  looks to be much harder that innitially expected. Sometimes, a full taxonomy 
  "refactor" is needed as we gain experience in a given area of expertise.
* At the same time we gain a powerful tool to create taxonomies and a potential
  base for future complex "ontologies".
* The topic.subtopic classification is also very useful for machine 
  learning "pipelines" potentially allowing to reduce dimensionality and 
  computation orders of magnitude (when compared to non tagged text).
* As an added bonus, the content classification works nicely when embedded as
  comments in the source code of any programming language.
