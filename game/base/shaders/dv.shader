textures/dv/sky
{
	qer_editorimage	textures/dv/env/dune_ft
	surfaceparm	sky
	surfaceparm	noimpact
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_sunExt	1 0.87 0.70 215 200 27 1.0 12
	q3map_sunExt	1 0.72 0.50 60 210 31 1.0 8
	q3map_skyLight	205 5
	q3map_lightRGB	0.80 0.86 1.0
	notc
	skyParms	textures/dv/env/dune 512 -
}

textures/dv/haze
{
	qer_editorimage	textures/fogs/fog
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	fog
	surfaceparm	trans
	q3map_nolightmap
	fogparms	( 0.84 0.70 0.52 ) 13000.0
}

textures/dv/sand_terrain
{
	qer_editorimage	textures/dv/sand
	q3map_nonplanar
	q3map_shadeAngle	110
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	24
	{
		map $lightmap
	}
	{
		map textures/dv/sand
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/dv/grain
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		detail
		tcMod scale 7.3 7.3
	}
}

textures/dv/ground_terrain
{
	qer_editorimage	textures/dv/ground
	q3map_nonplanar
	q3map_shadeAngle	110
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	12
	{
		map $lightmap
	}
	{
		map textures/dv/ground
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/dv/grain
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		detail
		tcMod scale 7.3 7.3
	}
}

textures/dv/ripple_terrain
{
	qer_editorimage	textures/dv/ripple
	q3map_nonplanar
	q3map_shadeAngle	110
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	24
	{
		map $lightmap
	}
	{
		map textures/dv/ripple
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/dv/grain
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		detail
		tcMod scale 7.3 7.3
	}
}

textures/dv/plaster_round
{
	qer_editorimage	textures/dv/plaster
	q3map_nonplanar
	q3map_shadeAngle	62
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/plaster
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/plaster2_round
{
	qer_editorimage	textures/dv/plaster2
	q3map_nonplanar
	q3map_shadeAngle	62
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/plaster2
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/adobe_round
{
	qer_editorimage	textures/dv/adobe
	q3map_nonplanar
	q3map_shadeAngle	62
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/adobe
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/clay_round
{
	qer_editorimage	textures/dv/clay
	q3map_nonplanar
	q3map_shadeAngle	62
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/clay
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/metal_round
{
	qer_editorimage	textures/dv/metal
	q3map_nonplanar
	q3map_shadeAngle	62
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/metal
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/cloth_red
{
	qer_editorimage	textures/dv/cloth_red
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/cloth_red
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/cloth_blue
{
	qer_editorimage	textures/dv/cloth_blue
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/cloth_blue
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/cloth_ochre
{
	qer_editorimage	textures/dv/cloth_ochre
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/cloth_ochre
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/cloth_green
{
	qer_editorimage	textures/dv/cloth_green
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/cloth_green
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/cloth_plain
{
	qer_editorimage	textures/dv/cloth_plain
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/cloth_plain
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/rug
{
	qer_editorimage	textures/dv/rug
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/rug
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/cable
{
	qer_editorimage	textures/dv/cable
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/cable
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/hessian_cloth
{
	qer_editorimage	textures/dv/hessian
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/dv/hessian
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/grime_low
{
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	nomarks
	surfaceparm	trans
	polygonOffset
	cull	twosided
	q3map_nolightmap
	{
		map textures/dv/grime_low
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/grime_top
{
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	nomarks
	surfaceparm	trans
	polygonOffset
	cull	twosided
	q3map_nolightmap
	{
		map textures/dv/grime_top
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/dv/window_glow
{
	qer_editorimage	textures/desert/light_yellow
	q3map_surfacelight	500
	q3map_lightRGB	1 0.62 0.28
	surfaceparm	nomarks
	q3map_nolightmap
	{
		map textures/desert/light_yellow
		rgbGen const ( 1 0.72 0.42 )
	}
}

gfx/dv/scope_ring
{
	nomipmaps
	cull	twosided
	{
		clampmap gfx/dv/scope_ring
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

gfx/dv/scope_mark
{
	nomipmaps
	cull	twosided
	{
		clampmap gfx/dv/scope_mark
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

gfx/dv/scope_mask
{
	nomipmaps
	cull	twosided
	{
		clampmap gfx/dv/scope_mask
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

gfx/dv/scope_tick
{
	nomipmaps
	cull	twosided
	{
		clampmap gfx/dv/scope_tick
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

// shown for a moment while a map is changed: black, so that films fade straight into the next scene
menu/art/unknownmap
{
	nomipmaps
	{
		map $whiteimage
		rgbGen const ( 0 0 0 )
	}
}

// a mirror (needs a misc_portal_surface close to it): the engine draws the room from behind, this lies over it as slightly cool glass
textures/dv/mirror
{
	qer_editorimage	textures/dv/plaster2
	surfaceparm	nolightmap
	surfaceparm	nomarks
	q3map_nolightmap
	portal
	{
		map $whiteimage
		blendFunc GL_DST_COLOR GL_ZERO
		rgbGen const ( 0.90 0.94 0.95 )
		depthWrite
	}
}

// the shield of Nara: clear in the middle, bright at the edge (alphaGen oneMinusDot is made in our renderer), tools/ui/make_power.py
models/dv/shield
{
	nopicmip
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	{
		map models/dv/shield_rim
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen entity
		alphaGen oneMinusDot
		tcMod scroll 0.05 0.03
	}
	{
		map models/dv/shield_veins
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen entity
		alphaGen oneMinusDot
		tcMod scroll -0.07 0.09
		tcMod turb 0 0.03 0 0.25
	}
}

models/dv/shield_hit
{
	nopicmip
	cull	twosided
	{
		clampmap models/dv/shield_hit
		blendFunc GL_ONE GL_ONE
		rgbGen entity
	}
}

gfx/dv/power_disc
{
	nomipmaps
	cull	twosided
	{
		clampmap gfx/dv/power_disc
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

gfx/dv/power_heal
{
	nomipmaps
	cull	twosided
	{
		clampmap gfx/dv/power_heal
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

gfx/dv/power_shield
{
	nomipmaps
	cull	twosided
	{
		clampmap gfx/dv/power_shield
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

gfx/dv/power_glow
{
	nomipmaps
	cull	twosided
	{
		clampmap gfx/dv/power_glow
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

// seen from inside
models/dv/shield_inside
{
	nopicmip
	cull	twosided
	{
		map models/dv/shield_veins
		blendFunc GL_ONE GL_ONE
		rgbGen entity
		tcMod scroll -0.07 0.09
		tcMod turb 0 0.03 0 0.25
	}
}
