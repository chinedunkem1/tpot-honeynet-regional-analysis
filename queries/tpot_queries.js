// T-Pot data-collection queries (Elasticsearch, run from the browser console).
//
// HOW TO RUN: open https://<VM-IP>:64297/ in Chrome while signed in to T-Pot,
// press F12, open the Console tab, paste this whole file, press Enter.
// Run it once on each sensor. It prints summary tables and downloads two files
// per sensor:  daily_<host>.csv  and  ips_<host>.json
//
// All times are UTC. Window = 1 Oct 00:00 to 15 Oct 00:00 (14 full days).
// The downloaded files are the input to analysis/analyse.py.
(async () => {
  const FROM = '2026-10-01T00:00:00Z';
  const TO   = '2026-10-15T00:00:00Z';
  const BIG  = 'Banatsync Srl';   // the dominant network, removed for the "without" figures
  const host = location.hostname;

  const W = { range: { '@timestamp': { gte: FROM, lt: TO } } };
  const T = t => ({ term: { 'type.keyword': t } });
  const es = async body => {
    const r = await fetch('/es/logstash-*/_search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    if (!r.ok) throw new Error('Elasticsearch returned ' + r.status);
    return r.json();
  };
  const save = (name, text, mime) => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: mime }));
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
  };

  // 1. Cowrie per day: events and unique IPs, all traffic and without the big network
  const d = await es({
    size: 0,
    query: { bool: { filter: [W, T('Cowrie')] } },
    aggs: { day: {
      date_histogram: { field: '@timestamp', calendar_interval: 'day', time_zone: 'UTC' },
      aggs: {
        ips: { cardinality: { field: 'src_ip.keyword' } },
        rest: {
          filter: { bool: { must_not: { term: { 'geoip.as_org.keyword': BIG } } } },
          aggs: { ips: { cardinality: { field: 'src_ip.keyword' } } }
        }
      }
    } }
  });
  const daily = d.aggregations.day.buckets.map(b => ({
    date: b.key_as_string.slice(0, 10),
    events: b.doc_count,
    unique_ips: b.ips.value,
    events_without_big: b.rest.doc_count,
    unique_ips_without_big: b.rest.ips.value
  }));
  console.log('1. Cowrie per day (' + host + ')');
  console.table(daily);

  // 2. Events per source IP, for concentration and for overlap between the two sensors
  const perIp = {};
  for (const t of ['Cowrie', 'Dionaea']) {
    const r = await es({
      size: 0,
      query: { bool: { filter: [W, T(t)] } },
      aggs: { ip: { terms: { field: 'src_ip.keyword', size: 20000 } } }
    });
    perIp[t] = r.aggregations.ip.buckets
      .filter(b => b.key !== '')
      .map(b => [b.key, b.doc_count]);
  }
  const conc = t => {
    const c = perIp[t].map(x => x[1]).sort((a, b) => b - a);
    const tot = c.reduce((a, b) => a + b, 0);
    const share = n => +(100 * c.slice(0, n).reduce((a, b) => a + b, 0) / tot).toFixed(1);
    return {
      honeypot: t, ips: c.length, events_with_ip: tot,
      top1_pct: share(1), top10_pct: share(10), top100_pct: share(100),
      median_events_per_ip: c[Math.floor(c.length / 2)],
      mean_events_per_ip: +(tot / c.length).toFixed(1)
    };
  };
  console.log('2. How concentrated is the traffic?');
  console.table([conc('Cowrie'), conc('Dionaea')]);

  // 3. Dionaea destination ports, and who sent the port 1433 (MSSQL) traffic
  const p = await es({
    size: 0,
    query: { bool: { filter: [W, T('Dionaea')] } },
    aggs: {
      port: { terms: { field: 'dest_port', size: 8 } },
      p1433: {
        filter: { term: { dest_port: 1433 } },
        aggs: {
          uniq: { cardinality: { field: 'src_ip.keyword' } },
          asn: { terms: { field: 'geoip.as_org.keyword', size: 5 } },
          cc:  { terms: { field: 'geoip.country_name.keyword', size: 5 } },
          ip:  { terms: { field: 'src_ip.keyword', size: 5 } }
        }
      }
    }
  });
  const rows = (agg, label) => agg.buckets.map(b => ({ [label]: b.key === '' ? '(no IP)' : b.key, events: b.doc_count }));
  console.log('3. Dionaea destination ports');
  console.table(rows(p.aggregations.port, 'port'));
  console.log('   Port 1433: ' + p.aggregations.p1433.doc_count + ' events from ' + p.aggregations.p1433.uniq.value + ' unique IPs');
  console.log('   Top networks on 1433'); console.table(rows(p.aggregations.p1433.asn, 'network'));
  console.log('   Top countries on 1433'); console.table(rows(p.aggregations.p1433.cc, 'country'));
  console.log('   Top IPs on 1433'); console.table(rows(p.aggregations.p1433.ip, 'ip'));

  // 4. Save the files for the Python step
  const header = 'date,events,unique_ips,events_without_big,unique_ips_without_big';
  const csv = [header].concat(daily.map(r => Object.values(r).join(','))).join('\n');
  save('daily_' + host + '.csv', csv, 'text/csv');
  save('ips_' + host + '.json', JSON.stringify(perIp), 'application/json');
  console.log('Done. Two files were downloaded: daily_' + host + '.csv and ips_' + host + '.json');
})();
