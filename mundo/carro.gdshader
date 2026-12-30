shader_type spatial;
// Uma superfície para o carro inteiro. A cor de cada vértice vem em raiz
// quadrada; o alfa diz o que é (lanterna de freio, pintura ou o resto) e
// quanta luz do céu chega ali.
uniform sampler2D folha : source_color, filter_linear_mipmap, hint_default_white;
uniform vec3 tinta : source_color = vec3(0.66,0.08,0.11);
uniform float metalica : hint_range(0.0,1.0) = 0.0;
uniform float freio : hint_range(0.0,4.0) = 0.04;

void fragment() {
	float classe = COLOR.a<0.325 ? 0.0 : (COLOR.a<0.675 ? 1.0 : 2.0);
	float luz = clamp((COLOR.a-classe*0.35)/0.30,0.0,1.0);
	float pintado = classe==1.0 ? 1.0 : 0.0;
	vec3 base = COLOR.rgb*COLOR.rgb*texture(folha,UV).rgb;
	ALBEDO = mix(base,tinta*texture(folha,UV).rgb,pintado)*(0.55+0.45*luz);
	METALLIC = mix(UV2.x,metalica*0.55,pintado);
	ROUGHNESS = mix(UV2.y,0.13+metalica*0.17,pintado);
	SPECULAR = 0.5;
	// O que é espelhado perde menos brilho nas sombras.
	AO = mix(luz,1.0,METALLIC*0.6);
	EMISSION = classe==0.0 ? base*freio : vec3(0.0);
}
