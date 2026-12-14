/* Open data (GOAL-5 A4): the downloads that scripts/build_app_data.py writes to data/open/, listed in the About dialog
 * and in the timeline's footer. Plain links; the README describes every field and the licences. */
export const OPEN_FILES: [string, string][] = [
  ['lines.geojson', 'track segments as traced (GeoJSON; the research geometry, not the rounded drawing)'],
  ['places.geojson', 'depots, car barns and other places (GeoJSON)'],
  ['events.csv', 'dated events with their citations and check status'],
  ['routes.csv', 'routes as operated at each dated snapshot'],
  ['sources.csv', 'the catalogued sources'],
  ['README.txt', 'what each field means; licences'],
];

export function OpenData({ headingId, as: H = 'h3' }: { headingId: string; as?: 'h2' | 'h3' }) {
  return (
    <section className="open-data" aria-labelledby={headingId}>
      <H id={headingId}>Data</H>
      <p className="meta">The atlas's record as files, with ids, dates as the sources give them, confidence, check status and citations.
        Free to reuse under CC0; quotations from other sources inside the text are not covered.</p>
      <ul>
        {OPEN_FILES.map(([f, what]) => <li key={f}><a href={`data/open/${f}`} download={f}>{f}</a> <span className="meta">{what}</span></li>)}
      </ul>
    </section>
  );
}

/** The About dialog's line (like its "Licences:" line; the dialog's headings stay the owner's). */
export function OpenDataLine() {
  return (
    <p className="about-lic open-data" id="about-data">Data (CC0; quotations from other sources excluded): {OPEN_FILES.map(([f, what], i) => (
      <span key={f}>{i > 0 && ' · '}<a href={`data/open/${f}`} download={f} title={what}>{f}</a></span>))}. The README describes every field.</p>
  );
}
