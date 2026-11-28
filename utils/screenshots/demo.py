"""The demo folders the screenshots are taken in: <root>/demo/weather-api (a small Rust project in git, with
changed, added and untracked files), weather-api-v1 (its previous version, to compare with) and photos (to rename).
Used by take_screenshots.py."""
import base64, hashlib, hmac, json, os, shutil, subprocess, time, zipfile

JWT_SECRET = 'weather-secret'

MAIN_V1 = '''use std::net::TcpListener;

mod config;
mod forecast;

fn main() -> std::io::Result<()> {
    let cfg = config::load("weather.toml")?;
    let listener = TcpListener::bind(&cfg.address)?;
    println!("listening on {}", cfg.address);
    for stream in listener.incoming() {
        forecast::handle(stream?, &cfg);
    }
    Ok(())
}
'''

MAIN_V2 = '''use std::net::TcpListener;
use std::thread;

mod cache;
mod config;
mod forecast;

/// Serves forecasts over HTTP; each connection gets its own thread.
fn main() -> std::io::Result<()> {
    let cfg = config::load("weather.toml")?;
    let cache = cache::Cache::new(cfg.cache_minutes);
    let listener = TcpListener::bind(&cfg.address)?;
    println!("weather-api {} listening on {}", env!("CARGO_PKG_VERSION"), cfg.address);
    for stream in listener.incoming() {
        let (cfg, cache) = (cfg.clone(), cache.clone());
        let stream = stream?;
        thread::spawn(move || forecast::handle(stream, &cfg, &cache));
    }
    Ok(())
}
'''

FORECAST = '''use std::io::{BufRead, BufReader, Write};
use std::net::TcpStream;

use crate::cache::Cache;
use crate::config::Config;

#[derive(Debug, Clone)]
pub struct Forecast {
    pub city: String,
    pub temp_c: f32,
    pub wind_kmh: u16,
    pub summary: &'static str,
}

pub fn handle(stream: TcpStream, cfg: &Config, cache: &Cache) {
    let mut reader = BufReader::new(&stream);
    let mut request = String::new();
    if reader.read_line(&mut request).is_err() {
        return;
    }
    // GET /forecast/<city> HTTP/1.1
    let city = request.split_whitespace().nth(1).and_then(|p| p.strip_prefix("/forecast/"));
    let body = match city {
        Some(c) => cache.get_or(c, || lookup(c, cfg)).to_json(),
        None => r#"{"error": "unknown path"}"#.to_string(),
    };
    let _ = write!(&stream, "HTTP/1.1 200 OK\\r\\nContent-Length: {}\\r\\n\\r\\n{}", body.len(), body);
}

fn lookup(city: &str, cfg: &Config) -> Forecast {
    let temp_c = 18.5 + (city.len() as f32) * 0.7 - cfg.offset;
    Forecast { city: city.to_string(), temp_c, wind_kmh: 12, summary: "partly cloudy" }
}

impl Forecast {
    pub fn to_json(&self) -> String {
        format!(
            r#"{{"city": "{}", "temp_c": {:.1}, "wind_kmh": {}, "summary": "{}"}}"#,
            self.city, self.temp_c, self.wind_kmh, self.summary
        )
    }
}
'''

CONFIG = '''use std::fs;
use std::io;

#[derive(Debug, Clone)]
pub struct Config {
    pub address: String,
    pub cache_minutes: u64,
    pub offset: f32,
}

pub fn load(path: &str) -> io::Result<Config> {
    let text = fs::read_to_string(path)?;
    let mut cfg = Config { address: "127.0.0.1:8080".into(), cache_minutes: 10, offset: 0.0 };
    for line in text.lines().map(str::trim).filter(|l| !l.starts_with('#')) {
        match line.split_once('=') {
            Some(("address", v)) => cfg.address = v.trim().trim_matches('"').to_string(),
            Some(("cache_minutes", v)) => cfg.cache_minutes = v.trim().parse().unwrap_or(10),
            _ => {}
        }
    }
    Ok(cfg)
}
'''

CACHE = '''use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use crate::forecast::Forecast;

#[derive(Clone)]
pub struct Cache {
    ttl: Duration,
    items: Arc<Mutex<HashMap<String, (Instant, Forecast)>>>,
}

impl Cache {
    pub fn new(minutes: u64) -> Self {
        Cache { ttl: Duration::from_secs(minutes * 60), items: Arc::default() }
    }

    pub fn get_or(&self, city: &str, make: impl FnOnce() -> Forecast) -> Forecast {
        let mut items = self.items.lock().unwrap();
        match items.get(city) {
            Some((at, f)) if at.elapsed() < self.ttl => f.clone(),
            _ => {
                let f = make();
                items.insert(city.to_string(), (Instant::now(), f.clone()));
                f
            }
        }
    }
}
'''

CARGO = '''[package]
name = "weather-api"
version = "0.3.0"
edition = "2021"
description = "A tiny HTTP service with weather forecasts"

[dependencies]

[profile.release]
lto = true
'''

README = '''# weather-api

A tiny HTTP service that answers `GET /forecast/<city>` with JSON.

## Run

    cargo run --release

Then open http://127.0.0.1:8080/forecast/lisbon

## Settings

`weather.toml` next to the program:

| Key | Default | Meaning |
|---|---|---|
| address | 127.0.0.1:8080 | where to listen |
| cache_minutes | 10 | how long a forecast is kept |
'''

TOML = '''# weather-api settings
address = "0.0.0.0:8080"
cache_minutes = 15
'''

FORECAST_JSON = json.dumps({"city": "Lisbon", "updated": "2026-11-28T09:00:00Z", "days": [
    {"date": "2026-11-28", "min_c": 11.2, "max_c": 17.8, "summary": "sunny"},
    {"date": "2026-11-29", "min_c": 12.0, "max_c": 16.4, "summary": "light rain"},
    {"date": "2026-11-30", "min_c": 10.5, "max_c": 15.9, "summary": "partly cloudy"}]}, separators=(',', ':'))


def jwt(secret: bytes) -> str:
    def b64(b):
        return base64.urlsafe_b64encode(b).rstrip(b'=').decode()
    head = b64(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(',', ':')).encode())
    body = b64(json.dumps({"sub": "weather-bot", "name": "Weather Bot", "role": "reader", "iat": 1795856400,
                           "exp": 1795942800}, separators=(',', ':')).encode())
    sig = b64(hmac.new(secret, f'{head}.{body}'.encode(), hashlib.sha256).digest())
    return f'{head}.{body}.{sig}'


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='\n', encoding='utf-8') as f:
        f.write(text)


def build(base):
    root = os.path.join(base, 'demo')
    app, v1 = os.path.join(root, 'weather-api'), os.path.join(root, 'weather-api-v1')

    def git(*a):
        subprocess.run(['git', '-c', 'user.name=demo', '-c', 'user.email=demo@example.com', *a], cwd=app,
                       check=True, capture_output=True)

    # the project, committed as version 0.2, then changed (modified, added, untracked files)
    write(f'{app}/Cargo.toml', CARGO)
    write(f'{app}/README.md', README)
    write(f'{app}/weather.toml', TOML)
    write(f'{app}/src/main.rs', MAIN_V1)
    write(f'{app}/src/config.rs', CONFIG)
    write(f'{app}/src/forecast.rs', FORECAST.replace(', cache: &Cache', '').replace('use crate::cache::Cache;\n', '')
          .replace('cache.get_or(c, || lookup(c, cfg))', 'lookup(c, cfg)'))
    write(f'{app}/.gitignore', '/target\n')
    write(f'{app}/docs/api.md', '# API\n\n`GET /forecast/<city>` returns the forecast as JSON.\n')
    write(f'{app}/tests/forecast.rs', '#[test]\nfn lisbon() {\n    assert!(true);\n}\n')
    git('init', '-q', '-b', 'main')
    git('add', '-A')
    git('commit', '-q', '-m', 'weather-api 0.2')
    shutil.copytree(app, v1, ignore=shutil.ignore_patterns('.git'))
    write(f'{app}/src/main.rs', MAIN_V2)
    write(f'{app}/src/forecast.rs', FORECAST)
    write(f'{app}/src/cache.rs', CACHE)
    git('add', 'src/cache.rs')
    write(f'{app}/samples/lisbon.json', FORECAST_JSON)
    write(f'{app}/samples/token.jwt', jwt(JWT_SECRET.encode()) + '\n')
    with zipfile.ZipFile(f'{app}/release-0.2.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for folder, _, files in os.walk(v1):
            for fn in files:
                full = os.path.join(folder, fn)
                z.write(full, os.path.relpath(full, v1))

    for i, name in enumerate(['IMG_0412.jpg', 'IMG_0413.jpg', 'IMG_0417.jpg', 'IMG_0420.jpg', 'IMG_0431.jpg']):
        p = os.path.join(root, 'photos', name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(os.urandom(180_000 + i * 37_000))
        t = time.mktime((2026, 8, 14 + i, 10 + i, 5 * i, 0, 0, 0, -1))
        os.utime(p, (t, t))
