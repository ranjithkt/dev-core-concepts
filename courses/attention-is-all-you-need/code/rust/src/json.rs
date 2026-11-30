//! A minimal JSON writer, so the crate can export numbers and weights without serde.
//!
//! Only writing is needed: the course pages and the PyTorch cross-check read the files.

use crate::matrix::Matrix;
use std::fmt::Write as _;

/// A JSON value.
#[derive(Clone, Debug, PartialEq)]
pub enum Json {
    /// `null`
    Null,
    /// `true` / `false`
    Bool(bool),
    /// An integer.
    Int(i64),
    /// A float; NaN and infinities are written as the strings "NaN", "Infinity", "-Infinity".
    Num(f64),
    /// A string.
    Str(String),
    /// An array.
    Arr(Vec<Json>),
    /// An object with keys in insertion order.
    Obj(Vec<(String, Json)>),
}

impl Json {
    /// Builds an object from `(key, value)` pairs.
    pub fn obj<K: Into<String>>(pairs: impl IntoIterator<Item = (K, Json)>) -> Json {
        Json::Obj(pairs.into_iter().map(|(k, v)| (k.into(), v)).collect())
    }

    /// Serialises with two-space indentation; arrays of plain numbers stay on one line.
    pub fn render(&self) -> String {
        let mut s = String::new();
        self.write(&mut s, 0);
        s.push('\n');
        s
    }

    fn is_scalar(&self) -> bool {
        !matches!(self, Json::Arr(_) | Json::Obj(_))
    }

    fn write(&self, s: &mut String, indent: usize) {
        let pad = "  ".repeat(indent + 1);
        match self {
            Json::Null => s.push_str("null"),
            Json::Bool(b) => s.push_str(if *b { "true" } else { "false" }),
            Json::Int(i) => {
                let _ = write!(s, "{i}");
            }
            Json::Num(x) => {
                if x.is_nan() {
                    s.push_str("\"NaN\"");
                } else if x.is_infinite() {
                    s.push_str(if *x > 0.0 {
                        "\"Infinity\""
                    } else {
                        "\"-Infinity\""
                    });
                } else {
                    // Debug prints the shortest text that reads back to the same f64.
                    let _ = write!(s, "{x:?}");
                }
            }
            Json::Str(t) => write_str(s, t),
            Json::Arr(items) => {
                if items.iter().all(Json::is_scalar) {
                    s.push('[');
                    for (i, it) in items.iter().enumerate() {
                        if i > 0 {
                            s.push_str(", ");
                        }
                        it.write(s, indent + 1);
                    }
                    s.push(']');
                } else {
                    s.push_str("[\n");
                    for (i, it) in items.iter().enumerate() {
                        s.push_str(&pad);
                        it.write(s, indent + 1);
                        s.push_str(if i + 1 < items.len() { ",\n" } else { "\n" });
                    }
                    s.push_str(&"  ".repeat(indent));
                    s.push(']');
                }
            }
            Json::Obj(pairs) => {
                s.push_str("{\n");
                for (i, (k, v)) in pairs.iter().enumerate() {
                    s.push_str(&pad);
                    write_str(s, k);
                    s.push_str(": ");
                    v.write(s, indent + 1);
                    s.push_str(if i + 1 < pairs.len() { ",\n" } else { "\n" });
                }
                s.push_str(&"  ".repeat(indent));
                s.push('}');
            }
        }
    }
}

fn write_str(s: &mut String, t: &str) {
    s.push('"');
    for ch in t.chars() {
        match ch {
            '"' => s.push_str("\\\""),
            '\\' => s.push_str("\\\\"),
            '\n' => s.push_str("\\n"),
            '\r' => s.push_str("\\r"),
            '\t' => s.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                let _ = write!(s, "\\u{:04x}", c as u32);
            }
            c => s.push(c),
        }
    }
    s.push('"');
}

impl From<f64> for Json {
    fn from(x: f64) -> Self {
        Json::Num(x)
    }
}

impl From<usize> for Json {
    fn from(x: usize) -> Self {
        Json::Int(i64::try_from(x).unwrap_or(i64::MAX))
    }
}

impl From<u64> for Json {
    fn from(x: u64) -> Self {
        Json::Int(i64::try_from(x).unwrap_or(i64::MAX))
    }
}

impl From<i64> for Json {
    fn from(x: i64) -> Self {
        Json::Int(x)
    }
}

impl From<bool> for Json {
    fn from(b: bool) -> Self {
        Json::Bool(b)
    }
}

impl From<&str> for Json {
    fn from(t: &str) -> Self {
        Json::Str(t.to_string())
    }
}

impl From<String> for Json {
    fn from(t: String) -> Self {
        Json::Str(t)
    }
}

impl<T: Into<Json>> From<Vec<T>> for Json {
    fn from(v: Vec<T>) -> Self {
        Json::Arr(v.into_iter().map(Into::into).collect())
    }
}

impl From<&[f64]> for Json {
    fn from(v: &[f64]) -> Self {
        Json::Arr(v.iter().map(|&x| Json::Num(x)).collect())
    }
}

impl From<&Matrix> for Json {
    fn from(m: &Matrix) -> Self {
        Json::from(m.to_rows())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn renders_nested_values_and_special_floats() {
        let j = Json::obj([
            ("a", Json::from(vec![1.0, f64::NAN])),
            ("b", Json::from("q\"x")),
            ("c", Json::from(3usize)),
        ]);
        let s = j.render();
        assert!(s.contains("\"a\": [1.0, \"NaN\"]"));
        assert!(s.contains("\"b\": \"q\\\"x\""));
        assert!(s.contains("\"c\": 3"));
    }
}
