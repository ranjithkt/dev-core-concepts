---
title: "Parsing, Encoding & Formatting"
course: "Code Organization Mastery"
part: "D · Lingo Concepts"
lesson: "d-08"
summary: "Role names for the components that move along the bytes ↔ structure ↔ text axis — parsers, codecs, and formatters."
---

[← Prev: Construction & Assembly](d-07-construction-and-assembly.md) · **D · Lingo Concepts → Parsing, Encoding & Formatting** · [Next: Analysis, Decision & Computation →](d-09-analysis-decision-and-computation.md)

# 🔤 Parsing, Encoding & Formatting

Every message that enters the city arrives as raw bytes and must be *understood*; every answer the city gives must be turned back into text or pixels a human or peer can read. These are the city's **translators, court stenographers, and printing presses** — the roles that travel along the **bytes ↔ structure ↔ text** axis. Get the *direction* right and the name almost picks itself. They all live by one rule: chop, shape, convert, or render — but never quietly do a neighbour's job.

**Tell the near-synonyms apart** (this is the whole point of the cluster):

| Family | Who does what |
| --- | --- |
| **Lexer · Tokenizer · Scanner · Parser** | The first three *chop* input into pieces — **Lexer** emits *classified* tokens (a state machine), **Tokenizer** just splits, **Scanner** reads one unit at a time. The **Parser** *shapes* those tokens into a tree. Chop ≠ shape. |
| **Marshaller · Encoder · Serializer** | All produce bytes. **Encoder** = value→wire/media format; **Marshaller** = encode *for RPC/transport* (adds framing/type info); **Serializer / Codec** = the symmetric object↔bytes pair ([homed in d-04](d-04-transformation-and-flow.md#serializer-codec)). |
| **Formatter · Printer · Renderer · Templater** | All emit output. **Formatter** = value→human text; **Printer** = structure→*source* text; **Templater** = template+data→text; **Renderer** = model/template→HTML/pixels. |

## Parser
🎯 **Turn a token stream into a structured tree.** Reach for it when flat tokens must become nested meaning (an AST). **DNA:** [Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter) + Composite. *Looks like:* Roslyn `Parser`, ANTLR-generated parsers. **Keep it honest:** a Parser *shapes*, it doesn't *evaluate* — hand execution to an Interpreter. The Tokenizer→Parser pipeline in one sketch:

```rust
enum Tok { Num(i64), Plus, Star }
enum Ast { Num(i64), Add(Box<Ast>, Box<Ast>), Mul(Box<Ast>, Box<Ast>) }

// 1. Tokenizer/Lexer — characters → a flat token stream (no structure yet).
fn tokenize(src: &str) -> Vec<Tok> {
    src.split_whitespace().map(|w| match w {
        "+" => Tok::Plus,
        "*" => Tok::Star,
        n   => Tok::Num(n.parse().unwrap()),
    }).collect()
}

// 2. Parser — tokens → a tree, by recursive descent (expr := term ('+' term)*).
struct P { toks: Vec<Tok>, i: usize }
impl P {
    fn expr(&mut self) -> Ast {
        let mut node = self.term();      // term() folds '*' into Mul the same way
        while let Some(Tok::Plus) = self.toks.get(self.i) {
            self.i += 1;                 // recursion is what turns flat → nested
            node = Ast::Add(node.into(), self.term().into());
        }
        node
    }
}
```

## Lexer
🎯 **Group characters into *classified* tokens.** The lowest rung: run a state machine over raw chars, emitting `Ident`, `Number`, `Plus`… **DNA:** State machine. *Looks like:* Roslyn `Lexer`, ANTLR Lexer. **Keep it honest:** a Lexer classifies, it never builds trees — that's the Parser's job (see the sketch above).

## Tokenizer
🎯 **Split input into tokens/pieces.** Like a Lexer but often *unclassified* — just cut the stream into words or subwords. **DNA:** Iterator. *Looks like:* HuggingFace `Tokenizer`, Java `StringTokenizer`. **Keep it honest:** don't smuggle grammar in — a Tokenizer chops, it doesn't parse.

## Scanner
🎯 **Read input sequentially, yielding tokens or lines.** Reach for it to pull one unit at a time off a stream. **DNA:** Iterator. *Looks like:* Go `bufio.Scanner`, Java `Scanner`. **Keep it honest:** a Scanner advances a cursor and hands back pieces; it shouldn't interpret them.

## Reader
🎯 **Pull data from a source stream.** The read half of I/O: "give me the next bytes/chars." **DNA:** Iterator + Adapter. *Looks like:* Rust `std::io::Read`, Java `Reader`. **Keep it honest:** a Reader transports bytes — decoding them into values belongs to a Decoder.

## Writer
🎯 **Push data to a sink stream.** The write half of I/O: accept bytes/chars and send them onward. **DNA:** Adapter. *Looks like:* Rust `std::io::Write`, Java `Writer`. **Keep it honest:** a Writer moves bytes; turning values into text is a Formatter's job.

## Compiler
🎯 **Translate source into a lower-level target language.** Reach for it to go from high-level source down to bytecode/machine code. **DNA:** Interpreter + Visitor (over the AST). *Looks like:* `rustc`, LLVM, `tsc`. **Keep it honest:** a Compiler *lowers* — if it runs the program itself instead, it's an Interpreter.

## Transpiler
🎯 **Translate source into a *peer-level* language.** Same abstraction level, different dialect (ES2022→ES5, TS→JS). **DNA:** Visitor. *Looks like:* Babel, SWC. **Keep it honest:** peer-to-peer only; dropping to a lower level makes it a Compiler.

## Interpreter
🎯 **Execute an AST/definition directly — no target emitted.** Walk the tree and *do* what it says. **DNA:** the GoF [Interpreter](../part-c-design-patterns/c-03-behavioral.md#interpreter) pattern — the machinery lives there, not re-taught here. *Looks like:* the CPython eval loop. **Keep it honest:** this is the *role* sense; don't confuse it with the architectural [interpreter / rule-engine style](../part-a-layering/a-05-more-architectural-styles.md#interpreter-and-rule-engine-architecture).

## Encoder
🎯 **Convert values → a wire/media representation.** Reach for it to serialize into a chosen on-the-wire format. **DNA:** Strategy (one per format). *Looks like:* Netty `MessageToByteEncoder`, x264. **Keep it honest:** an Encoder writes only; the read-back is the Decoder — a symmetric pair:

```rust
struct Frame { body: Vec<u8> }

// A codec is a symmetric pair: Encoder writes the wire form, Decoder reads it back.
trait Encoder { fn encode(&self, v: &Frame, out: &mut Vec<u8>); } // values → bytes
trait Decoder { fn decode(&self, buf: &[u8]) -> Option<Frame>; }  // bytes → values

struct LenPrefixed;                        // length-prefixed framing (one Strategy)
impl Encoder for LenPrefixed {
    fn encode(&self, v: &Frame, out: &mut Vec<u8>) {
        out.extend_from_slice(&(v.body.len() as u32).to_be_bytes());
        out.extend_from_slice(&v.body);
    }
}
impl Decoder for LenPrefixed {
    fn decode(&self, buf: &[u8]) -> Option<Frame> {
        let n = u32::from_be_bytes(buf.get(..4)?.try_into().ok()?) as usize;
        Some(Frame { body: buf.get(4..4 + n)?.to_vec() })
    }
}
```

## Decoder
🎯 **Convert a wire/media representation → values.** The inverse of the Encoder: bytes back into structs/frames. **DNA:** Strategy. *Looks like:* Netty `ByteToMessageDecoder`. **Keep it honest:** decode is pure translation — validating the payload belongs to a Validator, not here (see the pair above).

## Marshaller
🎯 **Serialize objects specifically for RPC/transport.** Like an Encoder, but adds the framing/type metadata a transport needs. **DNA:** Strategy. *Looks like:* JAXB `Marshaller`, gRPC marshaller. **Keep it honest:** it packages for the wire; business rules don't belong in a Marshaller.

## Unmarshaller
🎯 **Reconstruct objects from transport form.** The receive-side inverse of the Marshaller. **DNA:** Strategy. *Looks like:* JAXB `Unmarshaller`. **Keep it honest:** rebuild the object graph and stop — it's the decode half, not a home for domain logic. The full symmetric pair is a [Serializer / Codec](d-04-transformation-and-flow.md#serializer-codec).

## Formatter
🎯 **Render a value as human-readable text.** Reach for it to turn numbers/dates/structs into display strings. **DNA:** Strategy. *Looks like:* `rustfmt`, .NET `ICustomFormatter`. **Keep it honest:** a Formatter produces text for *humans*; machine round-tripping is an Encoder/Serializer.

## Printer
🎯 **Serialize a structure back to *source* text.** The inverse of a Parser: AST → code you can read. **DNA:** Visitor. *Looks like:* Prettier, AST pretty-printers. **Keep it honest:** a Printer reproduces source faithfully; style choices should be a Strategy, not ad-hoc edits.

## Renderer
🎯 **Turn a model/template into output — HTML, pixels, frames.** Reach for it at the presentation edge. **DNA:** Strategy + Composite (a tree of views). *Looks like:* the React renderer, Three.js `WebGLRenderer`. **Keep it honest:** a Renderer paints *from* a model; it must not mutate the model it draws.

## Templater
🎯 **Fill a template with data to produce text.** Reach for it for mail-merge-style output: template + context → string. **DNA:** Interpreter (over template directives). *Looks like:* Handlebars, Jinja2, Go `text/template`. **Keep it honest:** keep logic thin — a Templater interpolates, it isn't a place for business rules.

## Escaper
🎯 **Make text safe for a target syntax.** Encode characters so data can't break out into code (HTML, SQL, shell). **DNA:** Strategy (per target grammar). *Looks like:* OWASP Java Encoder, Go `html.EscapeString`. **Keep it honest:** escape for the *exact* sink — HTML-escaping won't save a SQL context.

## Sanitizer
🎯 **Strip unsafe content from input.** Remove or neutralize dangerous markup rather than merely escaping it. **DNA:** Filter + Strategy. *Looks like:* DOMPurify, OWASP Java HTML Sanitizer. **Keep it honest:** sanitize by allow-list, not deny-list — and don't confuse *removing* danger (Sanitizer) with *encoding* it (Escaper).

## 🎁 Takeaways
- **One axis names them all:** every role here sits on **bytes ↔ structure ↔ text**. Name the *direction* and you've named the role.
- **Chop vs shape:** Lexer / Tokenizer / Scanner cut input into pieces; only the **Parser** builds the tree. Keep the two apart.
- **Same bytes, different intent:** **Encoder** (→wire), **Marshaller** (→wire *for RPC*), and the symmetric **Serializer / Codec** (object↔bytes, homed in [d-04](d-04-transformation-and-flow.md#serializer-codec)).
- **Text out, four ways:** **Formatter** (value→human text), **Printer** (structure→source), **Templater** (template+data→text), **Renderer** (model→HTML/pixels).
- **Interpreter** here is the *role*; the GoF pattern lives in [c-03](../part-c-design-patterns/c-03-behavioral.md#interpreter), and the architectural rule-engine sense in [a-05](../part-a-layering/a-05-more-architectural-styles.md#interpreter-and-rule-engine-architecture).
- **Security pair:** an **Escaper** encodes danger for a sink; a **Sanitizer** removes it. Pick per target, prefer allow-lists.

[← Prev: Construction & Assembly](d-07-construction-and-assembly.md) · **D · Lingo Concepts → Parsing, Encoding & Formatting** · [Next: Analysis, Decision & Computation →](d-09-analysis-decision-and-computation.md)
