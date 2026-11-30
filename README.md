# NotePublishingApp
## Overview

This was a project I was working on in late 2024/early 2025 which was meant to be a no-code website builder for people who wanted to build information-rich websites. The idea was that already established software like Google Docs/Sheets, Notion publish, Obsidian Publish, Heptabase Publish, Miro, Excalidraw, Excel were great at conveying information in their own unique formats. However, if one is trying to convey very complex information, it's quite hard to do so in any one of these formats. 

For example, maybe you have some writings in Google Docs, some whiteboards in Miro, some data in Excel, and some notes in Notion. All on one topic. You will never beat Notion (or similar note taking apps) at writing notes due to the inline databases, hierarchical page nesting, slash command features etc. You'll never beat something like Google Docs at writing essay-like content (though of course there are other alternatives like Substack, Word etc.). You'll never beat a product like Miro or Heptabase for whiteboarding and making notes in a whiteboard. But if you wanted that meta-site of information, if you only used one of these formats it would be easy to get lost in it. There would probably be lots of links, and it would be hard to zoom out and see the bigger picture visualling. And it would be hard to annotate those links so the viewer knows what link is relevant to what. It would be hard to connect the dots. 

So the idea was to take inspiration from Heptabase and Alan Chan's "My Vision" essays - https://www.alanchan.me/writing and build a visual platform in which you can nest content from these various formats talked about in the previous paragraph, and annotate them. So essentially one can nest infinite whiteboards, and on those infinite whiteboards embed via iframes/URLs content in those already established formats. This works because pretty much every one of these "formats" we're talking about allows you to publish that content to a URL. And then on this meta-site one could add annotation around that so that the user can know which embedded content is useful for which topics and knows "how" to navigate the meta-site. Then to be able to click on these iframes and pop the information out so they can view it just like one was viewing that same website firsthand. 

A great example is something like `https://agingbiotech.info/contact/` - this is a great, information rich site on aging, with Excel spreadsheets in there. But really the author needed software to build this as a visually appealing, nested meta-site which was easy enough to navigate through. That's what I was aiming to do with this publishing app. 

## Reflections

As you'll see the app isn't quite complete. I got around 70% of the way there - the backend was fully complete and tested, and the frontend was a WIP but had lots of the logic complete to work with the backend, it was really finishing off iframes, the text editor and building the components which I had to do. You'll see the commit history will have tailed off around December/Jan 2024/2025. This is because I ran out of money personally, and then did contract work (some of which was with a few other more senior engineers)  to make money, and that led to more contract work, and also made me realise how many areas of CS/SWE I really needed to learn, so I ended up shelving the app and focusing on learning, which culminated in me working at `https://www.kioko.io` and building a CAD platform there which was a great experience. 

This was the first app I tried to build myself (had worked at startups on other apps but never built my own from scratch), and I've learnt a lot since then so would do things quite differently. Really it was working at Kioko alongside the brilliant engineers and founder which shaped a lot of the things I'd do differently if I was building this again. And the CTO `https://maxwellflitton.com/about/` has been by far the biggest driver of my learning since working on this app several years ago, we have worked on many projects since then.

Off the top of my head some things I'd do differently are -
- I'd build the whole backend in Rust, and I'd use `https://tokio.rs` Tokio to make it async multithreaded.
- I'd build as much of the frontend in WASM as possible instead of Typescript.
- I'd use Svelte not React for components. 
- I'd use a proper graph data structure in the backend to represent the nested whiteboards and content within them and serialise/deserialise that to bytes to store it in postgres, and load it into memory as and when I needed to use it. You can cache and load things intelligently to save CPU usage too. 
- I'd use websockets from the getgo and use Rust macros `https://doc.rust-lang.org/book/ch20-05-macros.html` to automatically do the contract serialisation/deserialisation when sending bytes over the wire.
- I'd use a Rust actor system `https://en.wikipedia.org/wiki/Actor_model` in the backend - and this would enable realtime collaboration from the getgo, and works a treat when combined with websockets.
- I'd also use WebGPU and allow users to build 3D mathematical objects on the infinite whiteboards of the meta-site. For example a curved surface, a sphere, a spline etc. And then say there was a site such as a public Google Docs sheet I wanted to embed, you could stream the pixels from that site onto the curved surfaces in this meta-site. And then add annotations around them. So it would be like having nested infinite whiteboards of curved billboards, each billboard conveying information, with the ability to pop out and view in more detail each billboard. It would truly be a digital times square of information. `https://worrydream.com/` Bret Victor is interesting in this kind of thinking.
- You could add a chatbot to the site, and generally use LLMs to augment this too.

I will probably work on a v2 of this at some point in the next few years not sure when.



