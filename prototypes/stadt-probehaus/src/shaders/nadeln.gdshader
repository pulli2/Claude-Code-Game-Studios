shader_type spatial;
render_mode cull_disabled, diffuse_burley, alpha_to_coverage;
// Nadelbäume: wie Laub, aber mit weicher Deckung in der Ferne.
#define NADELN
#include "laub.gdshaderinc"
