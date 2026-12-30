shader_type spatial;
render_mode blend_mix, depth_draw_never, shadows_disabled;
// Vidros, letreiros e frestas. Nas frestas (UV2.x = 2) a largura é calculada
// por pixel, para o risco continuar fino e liso de longe.
uniform sampler2D folha : source_color, filter_linear_mipmap, hint_default_white;

void fragment() {
	vec4 t = texture(folha,UV);
	ALBEDO = COLOR.rgb*COLOR.rgb*t.rgb;
	METALLIC = UV2.x;
	ROUGHNESS = UV2.y;
	SPECULAR = 0.6;
	ALPHA = COLOR.a*t.a;
	if (UV2.x>1.5) {
		float s = UV.x*2.0-1.0;
		float w = max(fwidth(s),0.001);
		ALBEDO = COLOR.rgb*COLOR.rgb;
		METALLIC = 0.0;
		SPECULAR = 0.1;
		ALPHA = COLOR.a*clamp((min(s+w*0.5,0.42)-max(s-w*0.5,-0.42))/w,0.0,1.0);
	}
}
