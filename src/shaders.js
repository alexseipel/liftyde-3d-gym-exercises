// All GLSL. Two colours per surface and hard edges, in three looks: mirror (0), outline (1), contour (2).

const HEAD = `#version 300 es
precision highp float; precision highp int;`;

// Dual quaternions keep the volume of shoulders and hips where plain skinning would collapse them.
const SKIN = `
uniform vec4 uJoints[128];
vec3 turn(vec4 q, vec3 v){ return v + 2.*cross(q.yzw, cross(q.yzw, v) + q.x*v); }
void rigid(int j, inout vec3 p, inout vec3 n){
  vec4 q = uJoints[2*j], t = uJoints[2*j+1];
  p = turn(q, p*vec3(1., 1., t.w)) + t.xyz; n = turn(q, n);
}
void skin(uvec4 j, vec4 w, inout vec3 p, inout vec3 n){
  vec4 r = vec4(0.), d = vec4(0.), first = uJoints[2*int(j.x)];
  for(int i = 0; i < 4; i++){
    vec4 q = uJoints[2*int(j[i])]; vec3 t = uJoints[2*int(j[i])+1].xyz;
    float s = dot(q, first) < 0. ? -w[i] : w[i];
    r += s*q; d += s*.5*vec4(-dot(t, q.yzw), q.x*t + cross(t, q.yzw));
  }
  float l = 1./length(r); r *= l; d *= l;
  p = turn(r, p) + 2.*(r.x*d.yzw - d.x*r.yzw + cross(r.yzw, d.yzw)); n = turn(r, n);
}`;

// Before the joints move the skin: ribs and belly fill with air, working muscles swell a little.
// Only what hangs on the spine (joints 1 to 4) breathes; the normal follows, so light and shadow breathe too.
const LIVING = `
uniform vec2 uLife; // breath, effort
vec3 breath(vec3 p){
  float ribs = smoothstep(1.02,1.25,p.z)*(1.-smoothstep(1.33,1.50,p.z)), belly = smoothstep(.95,1.04,p.z)*(1.-smoothstep(1.06,1.19,p.z));
  float front = smoothstep(.04,-.11,p.y), back = smoothstep(.02,.13,p.y);
  return vec3(p.x*(.055*ribs+.025*belly), -front*(.021*ribs+.013*belly)+back*.004*ribs, .006*ribs);
}
void living(uvec4 j, vec4 w, float pull, float edge, inout vec3 p, inout vec3 n){
  float trunk = 0.; for(int i = 0; i < 4; i++) if(j[i] >= 1u && j[i] <= 4u) trunk += w[i];
  if(uLife.x > 0. && trunk > .01){
    float s = uLife.x*trunk; vec3 d = breath(p), e = vec3(.01, 0., 0.);
    vec3 g = vec3(dot(breath(p+e.xyy)-d,n), dot(breath(p+e.yxy)-d,n), dot(breath(p+e.yyx)-d,n))/.01;
    p += s*d; n = normalize(n - s*g);
  }
  if(pull > 0.) p += n*pull*.0045*smoothstep(0., .55, edge);
}`;

// The outline is the same surface a little larger, seen from inside. It sits slightly deeper than it looks, so a fold
// of the body cannot poke through the skin in front of it. `depth` in metres.
const place = (depth) => `
  gl_Position = uView*vec4(p, 1.);
  if(uHull > 0.){ vec4 deep = uView*vec4(p + uForward*(${depth}), 1.); gl_Position.z = deep.z/deep.w*gl_Position.w; }`;

// On the trunk it sits much deeper, most of all at the front of the flanks and under the outer edge of the chest (`fold`):
// seen along the skin, the step of a muscle let a short piece of the outline through, which looked like a crack beside the
// abs or a stroke from the armpit into the chest. Hands lie close to other things and keep a thin gap, and so does the
// equipment. `rest` and `normal` are the point of the skin and its direction before the figure moves.
const OUTLINE_DEPTH = `
float outlineDepth(vec3 rest, vec3 normal, uvec4 joint, vec4 weight){
  float trunk = 0., hand = 0.;
  for(int i = 0; i < 4; i++){
    uint j = joint[i];
    if((j >= 1u && j <= 7u) || j == 26u) trunk += weight[i];
    if((j >= 10u && j <= 25u) || (j >= 29u && j <= 44u)) hand += weight[i];
  }
  float flank = smoothstep(.10, .13, abs(rest.x))*(1.-smoothstep(-.02, .01, rest.y))*smoothstep(1.14, 1.19, rest.z)*(1.-smoothstep(1.26, 1.31, rest.z));
  float fold = smoothstep(.09, .11, abs(rest.x))*(1.-smoothstep(.19, .21, abs(rest.x)))*(1.-smoothstep(-.05, -.03, rest.y))
    *smoothstep(1.29, 1.31, rest.z)*(1.-smoothstep(1.38, 1.40, rest.z))*smoothstep(0., .30, -normal.z);
  return .025 + trunk*(.025+.045*flank) - .013*hand + .06*fold;
}`;

export const BODY_VERTEX = HEAD + SKIN + LIVING + OUTLINE_DEPTH + `
layout(location=0) in vec3 aPosition; layout(location=1) in vec3 aNormal; layout(location=2) in uvec4 aJoint; layout(location=3) in vec4 aWeight;
layout(location=4) in uint aMuscle; layout(location=5) in float aEdge;
uniform mat4 uView; uniform uint uWorking, uHelping; uniform float uMirrored, uHull; uniform vec3 uForward;
out vec3 vPosition, vNormal; out vec2 vMuscle; out float vEdge;
void main(){
  bool works = ((uWorking>>aMuscle)&1u) == 1u, helps = ((uHelping>>aMuscle)&1u) == 1u;
  vec3 p = aPosition*2., n = aNormal; vEdge = aEdge;
  living(aJoint, aWeight, works ? uLife.y : 0., aEdge, p, n);
  skin(aJoint, aWeight, p, n);
  if(uMirrored > .5) p.z = -p.z;
  vPosition = p; vNormal = normalize(n); p += vNormal*uHull;
  vMuscle = vec2(works ? aEdge : -.6, helps ? aEdge : -.6);` + place('outlineDepth(aPosition*2., aNormal, aJoint, aWeight)') + `
}`;

// Equipment hangs on one joint (or on none: -1). Shoes know their joint per vertex (-2); 128 is added for the sole.
export const GEAR_VERTEX = HEAD + SKIN + `
layout(location=0) in vec3 aPosition; layout(location=1) in vec3 aNormal; layout(location=2) in uint aJoint;
uniform mat4 uView; uniform int uJoint; uniform float uScale, uMirrored, uHull; uniform vec3 uForward;
out vec3 vPosition, vNormal; flat out float vSole;
void main(){
  vec3 p = aPosition*uScale, n = aNormal; int j = uJoint; vSole = 0.;
  if(j == -2){ j = int(aJoint&127u); vSole = aJoint > 127u ? 1. : 0.; }
  if(j >= 0) rigid(j, p, n);
  if(uMirrored > .5) p.z = -p.z;
  vPosition = p; vNormal = n; p += normalize(n)*uHull;` + place('.012') + `
}`;

export const SCREEN_VERTEX = HEAD + `
out vec2 vUV;
void main(){ vec2 p = vec2((gl_VertexID<<1)&2, gl_VertexID&2); vUV = p; gl_Position = vec4(p*2.-1., 1., 1.); }`;

const COMMON = HEAD + `
uniform vec3 uEye, uRight, uUp, uForward, uGround, uAccent, uBody; uniform float uDark, uMirrored, uHeight; uniform int uLook;
const vec3 COBALT = vec3(.114,.251,.784), CHALK = vec3(.961,.945,.914), INK = vec3(.078,.094,.137);
vec3 tone(vec3 light, vec3 dark){ return mix(light, dark, uDark); }
vec3 pale(float k){ return mix(vec3(1.), uAccent, k); }              // the colour of the working muscles, thinned with white
vec3 shaded(vec3 c){ return .8*pow(c, vec3(1.4)); }                  // the same colour on the side without light
// 0 to 1 across one pixel, wherever e passes zero: a hard edge without stairs.
float over(float e){ return clamp(.5 + e/max(fwidth(e), 1e-4), 0., 1.); }
// The mirror image, as on a polished floor: whole, faint, and fainter with depth and towards the lower edge. It should be noticed second, never first.
void below(float z){ if(uMirrored > .5 && z > -.001) discard; }
vec3 faint(vec3 c, float z){ return uMirrored > .5 ? mix(uGround, c, .18*(1.-smoothstep(0., 1.5, -z))*smoothstep(0., .16, gl_FragCoord.y/uHeight)) : c; }
float key(vec3 n){ return .5 + .5*dot(n, normalize(-uForward*.45 - uRight*.62 + vec3(0., 0., .64))); }
// Share of the pixel covered by lines of width k (0 to 1 of the spacing) around whole numbers of y.
float lines(float y, float k){ float w = max(fwidth(y), 1e-5), d = abs(fract(y-.5)-.5); return mix(clamp((k*.5-d)/w+.5, 0., 1.), k, smoothstep(.45, .9, w)); }`;

export const BODY_FRAGMENT = COMMON + `
in vec3 vPosition, vNormal; in vec2 vMuscle; in float vEdge; out vec4 color;
uniform float uTime, uSpacing, uTide;
// The height lines stand still in space and the body moves through them. Below the tide they are blue.
vec3 contour(vec3 n, float facing, float working, float helping){
  float s = key(n), swell = .0035*sin(vPosition.x*13.+uTime*.9) + .0035*sin(vPosition.y*11.-uTime*.7);
  float tide = vPosition.z + swell - uTide, px = max(fwidth(tide), 1e-5), wet = clamp(.5-tide/px, 0., 1.), light = smoothstep(.12, .98, s);
  float bright = lines((vPosition.z+swell)/uSpacing, mix(.12, .66, light*light)), ink = lines((vPosition.z+swell)/uSpacing, mix(.62, .05, smoothstep(.25, .95, s)));
  vec3 above = tone(mix(vec3(.985,.982,.97), vec3(.42,.45,.66), ink), mix(vec3(.095,.135,.27), vec3(.75,.81,1.), bright*.95));
  vec3 below = tone(mix(COBALT, vec3(.86,.88,1.), bright*.85), mix(COBALT*.80, vec3(.80,.84,1.), bright*.92));
  vec3 c = mix(above, below, wet);
  c = mix(c*uBody, mix(tone(.96*pale(.5), .70*pale(.75)), tone(pale(.16), pale(.45)), bright*.8), helping);
  c = mix(c, mix(uAccent, pale(.16), bright*.8), working);
  c = mix(c, vec3(1.), (1.-smoothstep(1.2, 2.2, abs(tide)/px))*(1.-working)*uDark);
  return mix(c, tone(mix(INK, COBALT, .35), vec3(.018,.02,.05)), (1.-smoothstep(.16, .34, facing))*tone(vec3(.55), vec3(.80)).x);
}
void main(){
  below(vPosition.z);
  vec3 n = normalize(vNormal), c; float facing = max(dot(n, normalize(uEye-vPosition)), 0.);
  float shade = over(.20 - dot(n, normalize(-uForward*.40 - uRight*.68 + vec3(0., 0., .60)))), working = over(vMuscle.x), helping = over(vMuscle.y);
  if(uLook == 2){ color = vec4(contour(n, facing, working, helping), 1.); return; }
  if(uLook == 0){
    vec3 groove = mix(tone(vec3(.845,.85,.885), vec3(.78,.79,.85)), tone(vec3(.53,.545,.62), vec3(.36,.375,.47)), shade);
    vec3 muscle = mix(tone(vec3(1.), vec3(.95,.955,.98)), tone(vec3(.655,.67,.735), vec3(.47,.485,.58)), shade);
    c = mix(groove, muscle, over(vEdge))*uBody;
    c = mix(c, mix(pale(.46), shaded(pale(.46)), shade), helping);
    c = mix(c, mix(uAccent, shaded(uAccent), shade), working);
  } else {
    c = mix(tone(CHALK, vec3(.115,.12,.19)), tone(vec3(.86,.855,.82), vec3(.16,.17,.26)), shade)*uBody;
    c = mix(c, tone(pale(.41), .5*pale(.75)), helping); c = mix(c, uAccent, working);
    float e = fwidth(vEdge);                                               // a line around every muscle
    c = mix(c, tone(INK, CHALK), (1.-smoothstep(.55, 1.35, abs(vEdge)/max(e, 1e-5)))*.62*step(e, .4)*smoothstep(.15, .4, facing));
  }
  color = vec4(faint(c, vPosition.z), 1.);
}`;

export const GEAR_FRAGMENT = COMMON + `
in vec3 vPosition, vNormal; flat in float vSole; uniform vec3 uColor; uniform float uShine; out vec4 color;
void main(){
  below(vPosition.z);
  vec3 n = normalize(vNormal), c = mix(uColor, tone(vec3(.80,.805,.85), vec3(.66,.67,.74)), vSole); float s = key(n);
  if(uLook == 0) c *= mix(1., .74, over(.52-s));
  if(uLook == 2){
    c *= mix(1.-uShine, 1.+uShine*.55, smoothstep(.15, 1., s));
    c = mix(c, mix(c, vec3(.46,.51,.84), .60), (1.-smoothstep(.10, .38, max(dot(n, normalize(uEye-vPosition)), 0.)))*uDark*(1.-vSole));
  }
  color = vec4(faint(c, vPosition.z), 1.);
}`;

export const HULL_FRAGMENT = COMMON + `
out vec4 color;
void main(){ color = vec4(uLook == 0 ? tone(vec3(.122,.143,.213), vec3(.051,.059,.082)) : tone(INK, CHALK), 1.); }`;

export const FLOOR_FRAGMENT = COMMON + `
in vec2 vUV; uniform vec4 uFeet; uniform float uTan, uAspect, uTime; out vec4 color;
float wave(float r, float age){ float x = (r-.10-.70*age)/(.10+.05*age); return exp(-x*x)*exp(-age*.75)*min(1., age/.1); }
void main(){
  color = vec4(uGround, 1.);
  vec2 q = (vUV*2.-1.)*vec2(uAspect, 1.)*uTan; vec3 ray = normalize(uForward + uRight*q.x + uUp*q.y);
  if(uLook == 0 || ray.z > -.004) return;
  vec2 p = (uEye-ray*(uEye.z/ray.z)).xy;
  float under = exp(-dot(p-uFeet.xy, p-uFeet.xy)*40.) + exp(-dot(p-uFeet.zw, p-uFeet.zw)*40.);
  color.rgb *= 1.-.28*min(under, 1.);
  if(uLook == 1) return;
  float r = length(p-.5*(uFeet.xy+uFeet.zw)), hit = min(1., wave(r, mod(uTime, 3.)) + wave(r, mod(uTime+1.5, 3.)));
  color.rgb = mix(color.rgb, tone(mix(COBALT, INK, .1), vec3(.36,.50,.96)), lines(r/.075-hit*.35, .09+.45*hit)*smoothstep(2.1, .5, r)*(.34+.66*hit));
}`;
