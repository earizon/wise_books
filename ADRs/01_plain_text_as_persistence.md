<!-- { -->
# ADR 01: plaing text preferred over binary formats as "core" database

## Summary 1

* In the context of: taking notes for tens of years 
* facing: the problem of keeping content updated, classified and with no duplicates
* we decided for: a plain text data format 
* to achieve : an always maintanable solution
* accepting : lower performance.

## Discussion 1

* Notes are schema-less on their own nature. Using a binary format
  will provide little or no advantage over plain (unicode) text and lot of headaches.
* Binary formats are not human friendly, not text-editor, neither text-utils
  (grep, sed, sort, cut,...) friendly.
* Binary formats do not take advantage of common file-systems in 
  Linux/Mac/Windows.
* Binary formats are not resilient to buggy storage (magnetic/solid-state disks,...)
  A unique "broken" bit or segments will require non standard.
* Binary formats and not Git friendly. We loose a powerful, battle-tested and
  well-known versioning tool that also allows for offline distributed
  workgroup collaboration.
* If perfomance is needed, a periodic batch job can index and "zip" the text
  and deal with data in non-yet planned ways. If it works and scales for search
  engines like Google, it will also work for non-Internet scale projects.<br/>
  Documents for a company with  100.000 employees can be considered 
  "small data" if proper formats - markdown/text- is used. Modern SSD drivers
  and CPUs will digest the documents in a few minutes. <br/>
  In such sense the text document becomes a "source of true" or "event source",
  while binary formats will become a "view".

##  Solution 1

* Markdown was selected. It is human and computer friendly and keeps
  enough information to adapt to different display technologies:
  * electronic displays (converted to html then rendered by web browsers),
  * printed paper (as "raw" markdown or printed html page).
* Markdown is also very easy to extend to custom needs.

##  Consequences 1

* An initial markdown engine was created to render as "HTML" in browser.
* It works properly and shows a very decent speed for documents up to ~500 pages
  using not so modern hardware and software.
<!-- } -->
