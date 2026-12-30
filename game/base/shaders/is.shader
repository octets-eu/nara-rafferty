// the island
textures/is/land_terrain
{
	qer_editorimage	textures/is/land
	cull	twosided
	q3map_nonplanar
	q3map_shadeAngle	120
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	48
	q3map_tcGen ivector ( 28800 0 0 ) ( 0 21600 0 )
	{
		map $lightmap
	}
	{
		map textures/is/land
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod scale 130 97.5
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		detail
		tcMod scale 23.7 17.8
	}
}

textures/is/stone
{
	qer_editorimage	textures/is/stone
	q3map_lightmapSampleSize	24
	{
		map $lightmap
	}
	{
		map textures/is/stone
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

models/map_objects/is/stone
{
	qer_editorimage	textures/is/stone
	cull	twosided
	{
		map textures/is/stone
		rgbGen vertex
	}
}

models/map_objects/is/stone_in
{
	qer_editorimage	textures/is/stone_in
	cull	twosided
	{
		map textures/is/stone_in
		rgbGen vertex
	}
}

textures/is/sea
{
	qer_editorimage	textures/is/sea
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	water
	surfaceparm	nomarks
	q3map_material	Water
	q3map_nolightmap
	cull	twosided
	q3map_tcGen ivector ( 900 0 0 ) ( 0 900 0 )
	{
		map textures/is/sea
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		alphaGen const 0.78
		tcMod scroll 0.006 0.011
	}
	{
		map textures/is/glint
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.30 0.30 0.30 )
		tcMod scale 1.7 1.7
		tcMod scroll -0.013 0.017
	}
	{
		map textures/is/glint
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.45 0.45 0.45 )
		tcMod scale 0.31 0.31
		tcMod scroll 0.009 -0.005
	}
}

textures/is/seaside
{
	qer_editorimage	textures/is/sea
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	water
	surfaceparm	nodraw
	q3map_nolightmap
}

textures/is/haze
{
	qer_editorimage	textures/fogs/fog
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	fog
	surfaceparm	trans
	q3map_nolightmap
	fogparms	( 0.70 0.73 0.755 ) 17500.0
}

textures/is/sky
{
	qer_editorimage	textures/is/env/isle_ft
	surfaceparm	sky
	surfaceparm	noimpact
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_sunExt	1 0.97 0.92 85 215 40 14 12
	q3map_skyLight	330 5
	q3map_lightRGB	0.92 0.96 1.0
	notc
	skyParms	textures/is/env/isle 512 -
	{
		map textures/is/cloud
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod scale 1.5 1.5
		tcMod scroll 0.006 0.003
	}
}

textures/is/meadow_terrain
{
	qer_editorimage	textures/is/land
	cull	twosided
	q3map_nonplanar
	q3map_shadeAngle	120
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	48
	q3map_tcGen ivector ( 28800 0 0 ) ( 0 21600 0 )
	{
		map $lightmap
	}
	{
		map textures/is/land
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod scale 130 97.5
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		detail
		tcMod scale 23.7 17.8
	}
	{
		map textures/is/g_short
			surfaceSprites vertical 20 11 20 600
			ssFademax 1300
			ssFadescale 1
			ssVariance 0.8 0.9
			ssWind 0.5
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
	{
		map textures/is/g_tall
			surfaceSprites vertical 24 20 52 900
			ssFademax 1900
			ssFadescale 1
			ssVariance 0.5 0.8
			ssWind 0.8
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/is/wet_terrain
{
	qer_editorimage	textures/is/land
	cull	twosided
	q3map_nonplanar
	q3map_shadeAngle	120
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	48
	q3map_tcGen ivector ( 28800 0 0 ) ( 0 21600 0 )
	{
		map $lightmap
	}
	{
		map textures/is/land
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod scale 130 97.5
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		detail
		tcMod scale 23.7 17.8
	}
	{
		map textures/is/g_short
			surfaceSprites vertical 22 13 22 600
			ssFademax 1300
			ssFadescale 1
			ssVariance 0.8 0.8
			ssWind 0.5
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
	{
		map textures/is/g_rush
			surfaceSprites vertical 24 27 34 900
			ssFademax 2000
			ssFadescale 1
			ssVariance 0.6 0.8
			ssWind 0.5
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/is/moor_terrain
{
	qer_editorimage	textures/is/land
	cull	twosided
	q3map_nonplanar
	q3map_shadeAngle	120
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	48
	q3map_tcGen ivector ( 28800 0 0 ) ( 0 21600 0 )
	{
		map $lightmap
	}
	{
		map textures/is/land
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod scale 130 97.5
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		detail
		tcMod scale 23.7 17.8
	}
	{
		map textures/is/g_moor
			surfaceSprites vertical 25 15 21 700
			ssFademax 1600
			ssFadescale 1
			ssVariance 0.8 0.9
			ssWind 0.6
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
	{
		map textures/is/g_tall
			surfaceSprites vertical 24 20 70 900
			ssFademax 1900
			ssFadescale 1
			ssVariance 0.5 0.8
			ssWind 0.8
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/is/heather_terrain
{
	qer_editorimage	textures/is/land
	cull	twosided
	q3map_nonplanar
	q3map_shadeAngle	120
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	48
	q3map_tcGen ivector ( 28800 0 0 ) ( 0 21600 0 )
	{
		map $lightmap
	}
	{
		map textures/is/land
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod scale 130 97.5
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		detail
		tcMod scale 23.7 17.8
	}
	{
		map textures/is/g_heath
			surfaceSprites vertical 28 15 21 700
			ssFademax 1700
			ssFadescale 1
			ssVariance 0.7 0.6
			ssWind 0.15
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
	{
		map textures/is/g_moor
			surfaceSprites vertical 22 17 55 900
			ssFademax 1700
			ssFadescale 1
			ssVariance 0.6 0.8
			ssWind 0.6
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/is/bracken_terrain
{
	qer_editorimage	textures/is/land
	cull	twosided
	q3map_nonplanar
	q3map_shadeAngle	120
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	48
	q3map_tcGen ivector ( 28800 0 0 ) ( 0 21600 0 )
	{
		map $lightmap
	}
	{
		map textures/is/land
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod scale 130 97.5
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		detail
		tcMod scale 23.7 17.8
	}
	{
		map textures/is/g_fern
			surfaceSprites vertical 32 24 27 800
			ssFademax 1900
			ssFadescale 1
			ssVariance 0.6 0.6
			ssWind 0.35
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
	{
		map textures/is/g_short
			surfaceSprites vertical 22 12 36 600
			ssFademax 1300
			ssFadescale 1
			ssVariance 0.8 0.9
			ssWind 0.5
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/is/dune_terrain
{
	qer_editorimage	textures/is/land
	cull	twosided
	q3map_nonplanar
	q3map_shadeAngle	120
	q3map_lightmapAxis	z
	q3map_lightmapSampleSize	48
	q3map_tcGen ivector ( 28800 0 0 ) ( 0 21600 0 )
	{
		map $lightmap
	}
	{
		map textures/is/land
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod scale 130 97.5
	}
	{
		map textures/is/detail
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		detail
		tcMod scale 23.7 17.8
	}
	{
		map textures/is/g_dune
			surfaceSprites vertical 26 20 36 900
			ssFademax 1900
			ssFadescale 1
			ssVariance 0.7 0.8
			ssWind 0.9
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/map_objects/is/boulder
{
	qer_editorimage	textures/is/boulder
	{
		map textures/is/boulder
		rgbGen vertex
	}
}

// mist around the summits: every square turns to the eye
models/map_objects/is/mist
{
	qer_editorimage	textures/is/mist
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_noVertexShadows
	cull	twosided
	deformVertexes	autosprite
	{
		map textures/is/mist
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen const ( 0.66 0.69 0.715 )
	}
}

models/map_objects/is/moai_a
{
	qer_editorimage	textures/is/moai_a
	{
		map textures/is/moai_a
		rgbGen vertex
	}
}

models/map_objects/is/moai_b
{
	qer_editorimage	textures/is/moai_b
	{
		map textures/is/moai_b
		rgbGen vertex
	}
}

models/map_objects/is/moai_c
{
	qer_editorimage	textures/is/moai_c
	{
		map textures/is/moai_c
		rgbGen vertex
	}
}

models/map_objects/is/moai_raw
{
	qer_editorimage	textures/is/moai_raw
	{
		map textures/is/moai_raw
		rgbGen vertex
	}
}

// the walkers: drawn by dv_walkers.cpp, lit as figures

models/map_objects/is/moai_walk
{
	{
		map textures/is/moai_walk
		rgbGen lightingDiffuse
	}
	{
		map textures/is/moai_walk
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.20 0.20 0.20 )
	}
}

models/map_objects/is/elder
{
	{
		map textures/is/elder
		rgbGen lightingDiffuse
	}
	{
		map textures/is/elder
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.13 0.13 0.13 )
	}
}

models/map_objects/is/elder_dark
{
	{
		map textures/is/elder_dark
		rgbGen lightingDiffuse
	}
	{
		map textures/is/elder_dark
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.2 0.2 0.2 )
	}
}

models/map_objects/is/elder_wood
{
	{
		map textures/is/elder_wood
		rgbGen lightingDiffuse
	}
	{
		map textures/is/elder_wood
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.2 0.2 0.2 )
	}
}

models/map_objects/is/elder_beard
{
	cull	twosided
	{
		map textures/is/elder_beard
		alphaFunc GE128
		depthWrite
		rgbGen lightingDiffuse
	}
}

models/map_objects/is/elder_eye
{
	{
		map textures/is/elder_eye
		rgbGen identity
	}
	{
		map textures/is/elder_eye
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.35 0.35 0.35 )
		glow
	}
}

models/map_objects/is/rope
{
	cull	twosided
	{
		map textures/is/rope
		rgbGen vertex
	}
}

// the books and their candles

models/map_objects/is/book
{
	{
		map textures/is/book
		rgbGen lightingDiffuse
	}
	{
		map textures/is/book
		blendFunc GL_ONE GL_ONE
		rgbGen wave sin 0.42 0.16 0 0.35
	}
}

models/map_objects/is/book_pages
{
	{
		map textures/is/book_pages
		rgbGen lightingDiffuse
	}
	{
		map textures/is/book_pages
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.25 0.25 0.25 )
	}
}

models/map_objects/is/candle
{
	{
		map textures/is/candle
		rgbGen const ( 0.85 0.75 0.6 )
	}
}

models/map_objects/is/flame
{
	surfaceparm	nonsolid
	surfaceparm	nolightmap
	q3map_nolightmap
	cull	twosided
	deformVertexes	autosprite
	{
		map textures/is/flame
		blendFunc GL_ONE GL_ONE
		rgbGen wave noise 0.85 0.15 0 5
		glow
	}
}

// one of the walkers turns into light
models/map_objects/is/elder_light
{
	cull	twosided
	{
		map $whiteimage
		blendFunc GL_ONE GL_ONE
		rgbGen entity
	}
}

models/map_objects/is/soul
{
	cull	twosided
	{
		map textures/is/soul
		blendFunc GL_ONE GL_ONE
		rgbGen entity
		glow
	}
}

models/map_objects/is/beam
{
	cull	twosided
	{
		clampmap textures/is/beam
		blendFunc GL_ONE GL_ONE
		rgbGen vertex
	}
}

models/map_objects/is/rain
{
	nopicmip
	cull	twosided
	sort	nearest
	{
		clampmap textures/is/rain
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
		alphaGen vertex
	}
}

textures/is/cliff
{
	qer_editorimage	textures/is/cliff
	q3map_nonplanar
	q3map_shadeAngle	38
	q3map_lightmapSampleSize	24
	q3map_material	SolidRock
	{
		map $lightmap
	}
	{
		map textures/is/cliff
		blendFunc GL_DST_COLOR GL_ZERO
	}
}
