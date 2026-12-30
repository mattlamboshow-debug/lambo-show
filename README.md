# lambo-show

Fifteen news stories a day, with sources, commentary and Scripture.

## How it works

Each day is one file, `data/YYYY-MM-DD.json`, with exactly 15 stories. The first is the top story.
Run `python3 build.py` to rebuild `index.html`, `archive.html` and the pages in `archive/`.
The build stops if a story is missing a source link, commentary or Scripture. Don't edit the built pages by hand.

## Editorial rules

- Pick reported news. Skip op-eds, sermons, denominational statements and stories mainly about what a church leader thinks.
- News about churches (attacks, revivals, court cases) counts.
- Headlines and summaries stay neutral and factual, in our own words. Link to the original report, not a roundup.
- Commentary is two or three sentences plus a Scripture reference. It never sets dates or claims an event fulfills prophecy.
- Leave out anything that can't be sourced.
- Never blame a religious or ethnic group for events.
