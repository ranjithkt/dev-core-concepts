//! One error type for the whole crate.

use std::fmt;

/// Everything that can go wrong in this crate.
///
/// Shape errors are the linear-algebra version of a type error: multiplying a
/// 2x3 matrix by a 4x5 matrix is as meaningless as adding a `String` to a `bool`.
/// PyTorch reports the same mistake at run time ("mat1 and mat2 shapes cannot be
/// multiplied"); we do too, because sequence lengths are only known at run time.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Error {
    /// Two operands have incompatible shapes.
    Shape {
        /// The operation that failed, for example `"matmul"`.
        op: &'static str,
        /// Both shapes and what was expected.
        detail: String,
    },
    /// A token id is not in the vocabulary (or a row index is past the table).
    TokenOutOfRange {
        /// The offending id.
        token: usize,
        /// The vocabulary size (number of rows in the table).
        vocab: usize,
    },
    /// An argument breaks a documented precondition (for example an odd `d_model`).
    InvalidArgument {
        /// Which argument.
        what: &'static str,
        /// Why it is invalid.
        detail: String,
    },
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Error::Shape { op, detail } => write!(f, "shape error in {op}: {detail}"),
            Error::TokenOutOfRange { token, vocab } => {
                write!(
                    f,
                    "token id {token} is outside the vocabulary of {vocab} tokens"
                )
            }
            Error::InvalidArgument { what, detail } => write!(f, "invalid {what}: {detail}"),
        }
    }
}

impl std::error::Error for Error {}

/// Crate-wide result alias.
pub type Result<T> = std::result::Result<T, Error>;

pub(crate) fn shape(op: &'static str, detail: impl Into<String>) -> Error {
    Error::Shape {
        op,
        detail: detail.into(),
    }
}

pub(crate) fn invalid(what: &'static str, detail: impl Into<String>) -> Error {
    Error::InvalidArgument {
        what,
        detail: detail.into(),
    }
}
