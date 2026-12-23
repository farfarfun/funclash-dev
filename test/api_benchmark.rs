use funclash_profile::{picks::Picks, process_request, profile::plan_import};
use serde_json::{json, Value};
use std::{hint::black_box, time::Instant};

fn median(mut run: impl FnMut()) -> u128 {
    run();
    let mut times = [0; 5];
    for value in &mut times {
        let start = Instant::now();
        run();
        *value = start.elapsed().as_nanos();
    }
    times.sort();
    times[2]
}

#[cfg(baseline)]
fn select(picks: &Picks) {
    let token = picks.choose("group".into(), "A".into(), "B".into(), false);
    assert_eq!(picks.settle("group", token, true, "B"), None);
}

#[cfg(not(baseline))]
fn select(picks: &Picks) {
    use std::{
        future::{ready, Future},
        pin::pin,
        task::{Context, Poll, Waker},
    };
    let token = picks.choose("group".into(), "A".into());
    let command = picks.run(token, "1", Some("1"), "group", "B", |_, _| ready(true));
    assert_eq!(
        pin!(command).poll(&mut Context::from_waker(Waker::noop())),
        Poll::Ready("saved")
    );
}

fn main() {
    let directory = json!({"labels":[], "sources":[]});
    let args = json!({"profiles":directory,"ruleProviders":directory,"proxies":[],
        "groupNames":[], "reserved":["DIRECT"],"actions":["MATCH"],"overrides":{}})
    .to_string();
    let nodes: Vec<_> = (0..10000).map(|id| json!({
        "name":format!("node-{id}"), "type":"socks5", "server":format!("s{id}.example.org"), "port":443
    })).collect();
    let bytes = serde_json::to_vec(&json!({"proxies":nodes})).unwrap();
    let import = || plan_import(black_box(&bytes), &args).unwrap();
    let checked: Value = serde_json::from_str(&import()).unwrap();
    assert_eq!(checked["proxies"].as_array().unwrap().len(), nodes.len());
    drop(checked);
    let import_ns = median(|| {
        black_box(import());
    });
    let picks = Picks::default();
    let pick_ns = median(|| {
        for _ in 0..100000 {
            select(&picks);
        }
    }) / 100000;
    let events: Vec<_> = (0..10000)
        .map(|i| {
            json!({"domain":format!("n{i}.example.org"),
        "type":"A","rcode":"NOERROR","delay":25,"answers":["127.0.0.1"]})
        })
        .collect();
    let input =
        json!({"op":"activity","kind":"dns","query":"example.org","keywords":[],"rows":events})
            .to_string();
    let filter = || process_request(black_box(&input)).unwrap();
    assert_eq!(
        serde_json::from_str::<Vec<u32>>(&filter()).unwrap().len(),
        events.len()
    );
    let dns_ns = median(|| {
        black_box(filter());
    });
    let events_sec = events.len() as u128 * 1_000_000_000 / dns_ns;
    println!(
        "10k_import_ms={} pick_ns={} dns_events_per_second={events_sec}",
        import_ns / 1_000_000,
        pick_ns
    );
}
