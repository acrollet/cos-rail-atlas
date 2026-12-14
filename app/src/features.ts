/** Feature switches (owner request 2026-12-13 20:57). models: the 3D model viewer and every entry point to it (the
 *  "3D models" button, "View 3D reconstruction" in place panels, the roster's 3D links, view=model links). Off: links
 *  with view=model open the time map at their date, and the viewer's code is never loaded. The buildings' height on the
 *  tilted map is not part of this switch. tests/parity.py reads this file to choose its model checks. */
export const FEATURES: { models: boolean } = { models: false };
