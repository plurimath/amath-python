//! The CPython extension: `_amath_native` delegates to the engine's PyO3
//! transport, the way the amath gem's extension delegates to the magnus
//! tier. Parse semantics stay in the engine; this crate only names the
//! module the wheel imports.

use pyo3::prelude::*;

#[pymodule]
fn _amath_native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    amath::python::init(module)
}
