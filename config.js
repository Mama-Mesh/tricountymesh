// Tri-County Mesh live map settings.
// Leave SUPABASE_URL empty to show demo data (clearly labeled) while you set things up.
window.MESH_CONFIG = {
  SUPABASE_URL: "",        // e.g. "https://abcd1234.supabase.co"
  SUPABASE_ANON_KEY: "",   // the "anon public" key (safe to publish; it can only read)
  REFRESH_SECONDS: 15,     // how often the map checks for new data
  // Privacy: node positions are rounded to this many degrees before they are shown.
  // 0.02 is about 1.5 miles, so the map shows roughly where a node is, never a house.
  ROUND_DEGREES: 0.02,
  CENTER: [42.33, -75.25],
  ZOOM: 9
};
