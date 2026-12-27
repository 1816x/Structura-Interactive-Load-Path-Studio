use serde::{Deserialize, Serialize};
use std::collections::{HashMap, HashSet};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Model {
    nodes: Vec<Node>,
    bars: Vec<Bar>,
    supports: Vec<Support>,
    #[serde(default)]
    loads: Vec<Load>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Node {
    id: String,
    x: f64,
    y: f64,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Bar {
    id: String,
    i: String,
    j: String,
    #[serde(rename = "E")]
    modulus: f64,
    #[serde(rename = "A")]
    area: f64,
    allowable: Option<f64>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Support {
    node: String,
    #[serde(rename = "type")]
    kind: String,
    direction: Option<String>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Load {
    node: String,
    #[serde(default)]
    fx: f64,
    #[serde(default)]
    fy: f64,
}

#[derive(Debug, Serialize)]
pub struct Solution {
    u: Vec<f64>,
    r: Vec<f64>,
    axial: Vec<f64>,
}

type Checked<T> = Result<T, &'static str>;

fn cholesky(mut k: Vec<Vec<f64>>, mut f: Vec<f64>) -> Checked<Vec<f64>> {
    let n = k.len();
    let scale = k
        .iter()
        .enumerate()
        .map(|(i, row)| row[i].sqrt())
        .collect::<Vec<_>>();
    if scale.iter().any(|s| !s.is_finite() || *s <= 0.) {
        return Err("mechanism");
    }
    for i in 0..n {
        f[i] /= scale[i];
        for j in 0..=i {
            let mut a = k[i][j] / scale[i] / scale[j];
            for p in 0..j {
                a -= k[i][p] * k[j][p];
            }
            if i == j {
                if a <= 1e-10 {
                    return Err("mechanism");
                }
                k[i][i] = a.sqrt();
                f[i] /= k[i][i];
            } else {
                k[i][j] = a / k[j][j];
                f[i] -= k[i][j] * f[j];
            }
        }
    }
    for i in (0..n).rev() {
        for j in i + 1..n {
            f[i] -= k[j][i] * f[j];
        }
        f[i] /= k[i][i];
    }
    for (x, d) in f.iter_mut().zip(scale) {
        *x /= d;
    }
    Ok(f)
}

fn solve(m: Model) -> Checked<Solution> {
    if m.nodes.len() > 150 || m.bars.len() > 500 || m.loads.len() > 500 || m.nodes.is_empty() {
        return Err("size");
    }
    let n = 2 * m.nodes.len();
    let mut ids = HashMap::new();
    for (i, p) in m.nodes.iter().enumerate() {
        if p.id.is_empty() || ids.insert(p.id.as_str(), i).is_some() {
            return Err("invalid");
        }
    }
    let index = |id: &str| ids.get(id).copied().ok_or("invalid");
    let mut fixed = vec![false; n];
    for s in m.supports {
        let i = 2 * index(&s.node)?;
        if fixed[i] || fixed[i + 1] {
            return Err("invalid");
        }
        let pair = match (s.kind.as_str(), s.direction.as_deref()) {
            ("fijo", None) => [true, true],
            ("rodillo_x", None) | ("rodillo", Some("x")) => [true, false],
            ("rodillo_y", None) | ("rodillo", Some("y")) => [false, true],
            _ => return Err("invalid"),
        };
        fixed[i..i + 2].copy_from_slice(&pair);
    }
    let mut f = vec![0.; n];
    for load in m.loads {
        let i = 2 * index(&load.node)?;
        f[i] += load.fx;
        f[i + 1] += load.fy;
    }
    let mut k = vec![vec![0.; n]; n];
    let mut elements = Vec::new();
    let mut names = HashSet::new();
    for bar in m.bars {
        if bar.id.is_empty()
            || !names.insert(bar.id)
            || bar.modulus <= 0.
            || bar.area <= 0.
            || bar.allowable.is_some_and(|v| v <= 0.)
        {
            return Err("invalid");
        }
        let (i, j) = (index(&bar.i)?, index(&bar.j)?);
        let (a, b) = (&m.nodes[i], &m.nodes[j]);
        let (dx, dy) = (b.x - a.x, b.y - a.y);
        let len = dx.hypot(dy);
        if len <= 1e-9 {
            return Err("length");
        }
        let (c, s) = (dx / len, dy / len);
        let d = [2 * i, 2 * i + 1, 2 * j, 2 * j + 1];
        let t = [-c, -s, c, s];
        let stiffness = bar.modulus * bar.area / len;
        if !stiffness.is_finite() {
            return Err("invalid");
        }
        for a in 0..4 {
            for b in 0..4 {
                k[d[a]][d[b]] += stiffness * t[a] * t[b];
            }
        }
        elements.push((d, t, stiffness));
    }
    let free: Vec<_> = (0..n).filter(|&i| !fixed[i]).collect();
    if elements.is_empty() || free.len() > elements.len() {
        return Err("links");
    }
    let sub: Vec<Vec<f64>> = free
        .iter()
        .map(|&i| free.iter().map(|&j| k[i][j]).collect())
        .collect();
    let bound = sub
        .iter()
        .map(|row| row.iter().map(|v| v.abs()).sum::<f64>())
        .fold(0., f64::max);
    let mut shifted = sub.clone();
    for (i, row) in shifted.iter_mut().enumerate() {
        row[i] -= 1e-8 * bound;
    }
    cholesky(shifted, vec![0.; free.len()])?;
    let result = cholesky(sub, free.iter().map(|&i| f[i]).collect())?;
    let mut u = vec![0.; n];
    for (&i, x) in free.iter().zip(result) {
        u[i] = x;
    }
    let mut r = vec![0.; n];
    let tol = 1e-7 * f.iter().map(|v| v.abs()).fold(1., f64::max);
    for i in 0..n {
        let residual = k[i].iter().zip(&u).map(|(a, b)| a * b).sum::<f64>() - f[i];
        if fixed[i] {
            r[i] = residual;
        } else if residual.abs() > tol || !residual.is_finite() {
            return Err("precision");
        }
    }
    let axial: Vec<_> = elements
        .iter()
        .map(|(d, t, k)| k * (0..4).map(|i| u[d[i]] * t[i]).sum::<f64>())
        .collect();
    if u.iter().chain(&r).chain(&axial).any(|x| !x.is_finite()) {
        return Err("precision");
    }
    Ok(Solution { u, r, axial })
}

pub fn parse(input: &[u8]) -> Checked<Solution> {
    solve(serde_json::from_slice(input).map_err(|_| "invalid")?)
}

#[cfg(target_arch = "wasm32")]
mod wasm {
    use std::cell::RefCell;
    thread_local! {static BUFFER:RefCell<Vec<u8>>=const{RefCell::new(Vec::new())};}
    #[no_mangle]
    pub extern "C" fn reserve(len: usize) -> *mut u8 {
        BUFFER.with_borrow_mut(|v| {
            v.resize(len, 0);
            v.as_mut_ptr()
        })
    }
    #[no_mangle]
    pub extern "C" fn run() -> usize {
        BUFFER.with_borrow_mut(|v| {
            *v = match super::parse(v) {
                Ok(s) => serde_json::to_vec(&s).unwrap(),
                Err(e) => serde_json::to_vec(&serde_json::json!({"error":e})).unwrap(),
            };
            v.len()
        })
    }
    #[no_mangle]
    pub extern "C" fn output() -> *const u8 {
        BUFFER.with_borrow(|v| v.as_ptr())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const TRI: &[u8] = include_bytes!("../../../ejemplos/triangular.json");
    #[test]
    fn triangle() {
        let s = parse(TRI).unwrap();
        assert!((s.r[1] - 5000.).abs() < 1e-8 && (s.r[3] - 5000.).abs() < 1e-8);
        assert!((s.axial[0] - 10000. / 3.).abs() < 1e-8);
        assert!((s.axial[1] + 5000. * 13f64.sqrt() / 3.).abs() < 1e-8);
        assert!((s.u[2] - 4. / 30000.).abs() < 1e-12);
    }
    #[test]
    fn unstable() {
        assert_eq!(
            parse(include_bytes!("../../../ejemplos/inestable-colineal.json")).unwrap_err(),
            "mechanism"
        );
        assert_eq!(
            parse(include_bytes!(
                "../../../ejemplos/inestable-faltan-barras.json"
            ))
            .unwrap_err(),
            "links"
        );
    }
    #[test]
    fn almost_flat() {
        let mut m: Model = serde_json::from_slice(TRI).unwrap();
        m.nodes[2].y = 1e-5;
        assert_eq!(solve(m).unwrap_err(), "mechanism");
    }
    #[test]
    fn empty_structure() {
        let mut m: Model = serde_json::from_slice(TRI).unwrap();
        m.bars.clear();
        m.nodes.truncate(1);
        m.supports.truncate(1);
        m.loads.clear();
        assert_eq!(solve(m).unwrap_err(), "links");
    }
    #[test]
    fn invalid() {
        let mut m: Model = serde_json::from_slice(TRI).unwrap();
        m.nodes[1].x = 0.;
        assert_eq!(solve(m).unwrap_err(), "length");
        assert_eq!(
            parse(include_bytes!("../../../ejemplos/viga-simple.json")).unwrap_err(),
            "invalid"
        );
    }
}
