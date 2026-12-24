use funclash_common::activity::Activity;
use serde_json::json;
use std::time::Instant;
use tokio::sync::broadcast;

fn main() {
    let count: usize = std::env::args().nth(1).unwrap().parse().unwrap();
    let (tx, rx) = broadcast::channel(16);
    let mut activity = Activity::new(rx, tx.subscribe());
    let query = json!({"view":"live","paged":true,"query":"stress.test"});
    let rows: Vec<_> = (0..count)
        .map(|i| {
            json!({
                "id": i.to_string(), "download":i, "upload":i * 2,
                "metadata":{"network":"tcp","host":"stress.test","destinationPort":443},
                "rule":"MATCH","chains":["Proxy"]
            })
        })
        .collect();
    let snapshot = json!({"connections":rows});
    drop(rows);
    let start = Instant::now();
    let page = activity.rows(|| snapshot, &query).unwrap();
    let build = start.elapsed();
    assert_eq!(page["rows"].as_array().unwrap().len(), 200);
    let start = Instant::now();
    let next = json!({"snapshot":page["snapshot"], "cursor":page["next"],
                      "view":"live","paged":true,"query":"stress.test"});
    let more = activity
        .rows(|| panic!("unexpected snapshot"), &next)
        .unwrap();
    assert_eq!(more["rows"].as_array().unwrap().len(), 200);
    assert_ne!(page["rows"][0]["id"], more["rows"][0]["id"]);
    println!(
        "connections={count} first_us={} next_us={}",
        build.as_micros(),
        start.elapsed().as_micros()
    );
}
