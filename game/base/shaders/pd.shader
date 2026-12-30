textures/pd/marble
{
	qer_editorimage	textures/pd/marble
	{
		map $lightmap
	}
	{
		map textures/pd/marble
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/marble_wall
{
	q3map_lightmapSampleSize	12
	qer_editorimage	textures/pd/marble_wall
	{
		map $lightmap
	}
	{
		map textures/pd/marble_wall
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/marble_grey
{
	qer_editorimage	textures/pd/marble_grey
	{
		map $lightmap
	}
	{
		map textures/pd/marble_grey
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/paving
{
	q3map_lightmapSampleSize	14
	qer_editorimage	textures/pd/paving
	{
		map $lightmap
	}
	{
		map textures/pd/paving
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/wood
{
	qer_editorimage	textures/pd/wood
	{
		map $lightmap
	}
	{
		map textures/pd/wood
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/iron
{
	qer_editorimage	textures/pd/iron
	{
		map $lightmap
	}
	{
		map textures/pd/iron
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/leaf
{
	qer_editorimage	textures/pd/leaf
	{
		map $lightmap
	}
	{
		map textures/pd/leaf
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/marble_round
{
	qer_editorimage	textures/pd/marble
	q3map_nonplanar
	q3map_shadeAngle	62
	{
		map $lightmap
	}
	{
		map textures/pd/marble
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/leaf_round
{
	qer_editorimage	textures/pd/leaf
	q3map_nonplanar
	q3map_shadeAngle	62
	{
		map $lightmap
	}
	{
		map textures/pd/leaf
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/cloth_red
{
	qer_editorimage	textures/pd/cloth_red
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/pd/cloth_red
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/cloth_green
{
	qer_editorimage	textures/pd/cloth_green
	surfaceparm	nonsolid
	surfaceparm	nomarks
	cull	twosided
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/pd/cloth_green
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/water
{
	qer_editorimage	textures/pd/water
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	cull	twosided
	{
		map textures/pd/water
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod turb 0 0.06 0 0.25
		tcMod scroll 0.02 0.03
	}
}

textures/pd/stream
{
	qer_editorimage	textures/pd/stream
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	cull	twosided
	{
		map textures/pd/stream
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		tcMod scroll 0 -1.4
	}
}

textures/pd/lawn
{
	qer_editorimage	textures/pd/lawn
	q3map_lightmapSampleSize	16
	{
		map $lightmap
	}
	{
		map textures/pd/lawn
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/tiles
{
	qer_editorimage	textures/pd/tiles
	q3map_lightmapSampleSize	12
	{
		map $lightmap
	}
	{
		map textures/pd/tiles
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/earth
{
	qer_editorimage	textures/pd/earth
	{
		map $lightmap
	}
	{
		map textures/pd/earth
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/steel
{
	qer_editorimage	textures/pd/steel
	{
		map $lightmap
	}
	{
		map textures/pd/steel
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/copper_round
{
	qer_editorimage	textures/pd/copper
	q3map_nonplanar
	q3map_shadeAngle	62
	{
		map $lightmap
	}
	{
		map textures/pd/copper
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/copper
{
	qer_editorimage	textures/pd/copper
	{
		map $lightmap
	}
	{
		map textures/pd/copper
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/skid
{
	qer_editorimage	textures/pd/skid
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_noTJunc
	polygonOffset
	cull	twosided
	{
		map textures/pd/skid
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/scorch
{
	qer_editorimage	textures/pd/scorch
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_noTJunc
	polygonOffset
	cull	twosided
	{
		map textures/pd/scorch
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/furrow
{
	qer_editorimage	textures/pd/furrow
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_noTJunc
	polygonOffset
	cull	twosided
	{
		map textures/pd/furrow
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
	}
}

textures/pd/coin
{
	qer_editorimage	textures/pd/coin
	surfaceparm	nonsolid
	surfaceparm	nonopaque
	surfaceparm	trans
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_noTJunc
	polygonOffset
	cull	twosided
	{
		map textures/pd/coin
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
	}
}

models/pd/hull
{
	qer_editorimage	models/pd/hull
	cull	twosided
	{
		map models/pd/hull
		rgbGen vertex
	}
}

models/pd/inner
{
	qer_editorimage	models/pd/inner
	cull	twosided
	{
		map models/pd/inner
		rgbGen vertex
	}
}

models/pd/bark
{
	qer_editorimage	models/pd/bark
	cull	twosided
	{
		map models/pd/bark
		rgbGen vertex
	}
}

models/pd/leaves
{
	qer_editorimage	models/pd/leaves
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	alphashadow
	surfaceparm	nomarks
	{
		map models/pd/leaves
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/pd/fl_red
{
	qer_editorimage	models/pd/fl_red
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	alphashadow
	surfaceparm	nomarks
	{
		map models/pd/fl_red
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/pd/fl_white
{
	qer_editorimage	models/pd/fl_white
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	alphashadow
	surfaceparm	nomarks
	{
		map models/pd/fl_white
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/pd/fl_violet
{
	qer_editorimage	models/pd/fl_violet
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	alphashadow
	surfaceparm	nomarks
	{
		map models/pd/fl_violet
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

textures/pd/hill
{
	qer_editorimage	textures/pd/hill
	q3map_lightmapSampleSize	64
	{
		map $lightmap
	}
	{
		map textures/pd/hill
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/sky
{
	qer_editorimage	textures/pd/env/day_ft
	surfaceparm	sky
	surfaceparm	noimpact
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_sunExt	1 0.93 0.78 540 222 58 1.0 12
	q3map_skyLight	680 5
	q3map_lightRGB	0.95 0.95 1.0
	notc
	skyParms	textures/pd/env/day 512 -
}

gfx/pd/coins
{
	cull	twosided
	{
		map gfx/pd/coins
		rgbGen vertex
	}
}

gfx/pd/glint
{
	cull	twosided
	{
		map gfx/pd/glint
		blendFunc GL_ONE GL_ONE
		rgbGen vertex
	}
}

textures/pd/lawn_dry
{
	qer_editorimage	textures/pd/lawn_dry
	q3map_lightmapSampleSize	16
	{
		map $lightmap
	}
	{
		map textures/pd/lawn_dry
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/sky2
{
	qer_editorimage	textures/pd/env/two_ft
	surfaceparm	sky
	q3map_lightImage	textures/pd/marble_floor
	surfaceparm	noimpact
	surfaceparm	nomarks
	surfaceparm	nolightmap
	q3map_nolightmap
	q3map_sunExt	1 0.95 0.84 400 256 34 0.5 8
	q3map_sunExt	1 0.56 0.28 300 76 22 0.4 8
	q3map_skyLight	650 5
	q3map_lightRGB	0.95 0.97 1.0
	notc
	skyParms	textures/pd/env/two 512 -
}

textures/pd/marble_floor
{
	q3map_lightmapSampleSize	8
	qer_editorimage	textures/pd/marble_wall
	{
		map $lightmap
	}
	{
		map textures/pd/marble_floor
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

models/pd/leaves_dry
{
	qer_editorimage	models/pd/leaves_dry
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	alphashadow
	surfaceparm	nomarks
	{
		map models/pd/leaves_dry
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/pd/stones1
{
	qer_editorimage	models/pd/stones1
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nomarks
	polygonOffset
	cull	twosided
	{
		map models/pd/stones1
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

models/pd/stones2
{
	qer_editorimage	models/pd/stones2
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nomarks
	polygonOffset
	cull	twosided
	{
		map models/pd/stones2
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

models/pd/column
{
	qer_editorimage	models/pd/column
	{
		map models/pd/column
		rgbGen vertex
	}
}

textures/pd/ground2
{
	qer_editorimage	textures/pd/ground2
	q3map_lightmapSampleSize	14
	{
		map $lightmap
	}
	{
		map textures/pd/ground2
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/dv/grain
		blendFunc GL_DST_COLOR GL_SRC_COLOR
		detail
		tcMod scale 19.909 19.909
	}
}

models/pd/street
{
	qer_editorimage	models/pd/street
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nomarks
	polygonOffset
	cull	twosided
	{
		map models/pd/street
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

models/pd/street0
{
	qer_editorimage	models/pd/street0
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nomarks
	polygonOffset
	cull	twosided
	{
		map models/pd/street0
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

models/pd/grove
{
	qer_editorimage	models/pd/grove
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	alphashadow
	surfaceparm	nomarks
	{
		map models/pd/grove
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/pd/patch
{
	qer_editorimage	models/pd/patch
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nomarks
	polygonOffset
	cull	twosided
	{
		map models/pd/patch
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

textures/pd/old_440
{
	qer_editorimage	textures/pd/old_440
	q3map_lightmapSampleSize	11
	{
		map $lightmap
	}
	{
		map textures/pd/old_440
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/old_plain
{
	qer_editorimage	textures/pd/old_plain
	q3map_lightmapSampleSize	11
	{
		map $lightmap
	}
	{
		map textures/pd/old_plain
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/old_marble
{
	qer_editorimage	textures/pd/old_marble
	q3map_lightmapSampleSize	11
	{
		map $lightmap
	}
	{
		map textures/pd/old_marble
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/old_floor
{
	qer_editorimage	textures/pd/old_floor
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/pd/old_floor
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

models/pd/column_old
{
	qer_editorimage	models/pd/column_old
	{
		map models/pd/column_old
		rgbGen vertex
	}
}

models/pd/tuft
{
	qer_editorimage	models/pd/tuft
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	alphashadow
	surfaceparm	nomarks
	{
		map models/pd/tuft
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/pd/drift
{
	qer_editorimage	models/pd/drift
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nomarks
	polygonOffset
	cull	twosided
	{
		map models/pd/drift
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen vertex
	}
}

textures/pd/old_380
{
	qer_editorimage	textures/pd/old_380
	q3map_lightmapSampleSize	11
	{
		map $lightmap
	}
	{
		map textures/pd/old_380
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/old_500
{
	qer_editorimage	textures/pd/old_500
	q3map_lightmapSampleSize	11
	{
		map $lightmap
	}
	{
		map textures/pd/old_500
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/old_round
{
	q3map_nonplanar
	q3map_shadeAngle	62
	qer_editorimage	textures/pd/old_marble
	q3map_lightmapSampleSize	11
	{
		map $lightmap
	}
	{
		map textures/pd/old_marble
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

// mosaic floors, payday/make_mosaic.py; dvGlint: x y z strength of the doors and windows that shine on the stones (tr_arb.cpp)
textures/pd/mos_temple
{
	qer_editorimage	textures/pd/mos_temple
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_temple
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/mos_temple_n
		blendFunc GL_ONE GL_ONE
		dvGlint 1239 845 147 1.2  1619 1105 147 1.2  -132 1494 147 1.2  -173 1952 147 1.2  -1239 845 147 1.2  -1619 1105 147 1.2
	}
}

textures/pd/mos_left
{
	qer_editorimage	textures/pd/mos_left
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_left
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/mos_left_n
		blendFunc GL_ONE GL_ONE
		dvGlint -1312 -727 147 1.4  -1472 -286 164 0.6  -1434 -439 164 0.6  -1381 -586 164 0.6  -1229 -860 164 0.6  -1132 -984 164 0.6  -1004 -1115 164 0.6
	}
}

textures/pd/mos_right
{
	qer_editorimage	textures/pd/mos_right
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_right
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/mos_right_n
		blendFunc GL_ONE GL_ONE
		dvGlint 1312 -727 147 1.4  1004 -1115 164 0.6  1132 -984 164 0.6  1229 -860 164 0.6  1381 -586 164 0.6  1434 -439 164 0.6  1472 -286 164 0.6
	}
}

textures/pd/mos_t1
{
	qer_editorimage	textures/pd/mos_t1
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_t1
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/mos_t1_n
		blendFunc GL_ONE GL_ONE
		dvGlint 1239 845 147 1.2  1619 1105 147 1.2  -132 1494 147 1.2  -173 1952 147 1.2  -1239 845 147 1.2  -1619 1105 147 1.2
	}
}

textures/pd/mos_t2
{
	qer_editorimage	textures/pd/mos_t2
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_t2
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/mos_t2_n
		blendFunc GL_ONE GL_ONE
		dvGlint 1239 845 147 1.2  1619 1105 147 1.2  -132 1494 147 1.2  -173 1952 147 1.2  -1239 845 147 1.2  -1619 1105 147 1.2
	}
}

textures/pd/mos_t3
{
	qer_editorimage	textures/pd/mos_t3
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_t3
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/mos_t3_n
		blendFunc GL_ONE GL_ONE
		dvGlint 1239 845 147 1.2  1619 1105 147 1.2  -132 1494 147 1.2  -173 1952 147 1.2  -1239 845 147 1.2  -1619 1105 147 1.2
	}
}

textures/pd/mos_l1
{
	qer_editorimage	textures/pd/mos_l1
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_l1
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/mos_l1_n
		blendFunc GL_ONE GL_ONE
		dvGlint -1312 -727 147 1.4  -1472 -286 164 0.6  -1434 -439 164 0.6  -1381 -586 164 0.6  -1229 -860 164 0.6  -1132 -984 164 0.6  -1004 -1115 164 0.6
	}
}

textures/pd/mos_r1
{
	qer_editorimage	textures/pd/mos_r1
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_r1
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/mos_r1_n
		blendFunc GL_ONE GL_ONE
		dvGlint 1312 -727 147 1.4  1004 -1115 164 0.6  1132 -984 164 0.6  1229 -860 164 0.6  1381 -586 164 0.6  1434 -439 164 0.6  1472 -286 164 0.6
	}
}

textures/pd/mos_pool
{
	qer_editorimage	textures/pd/mos_pool
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_pool
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

// halls of temple and palaces, payday/make_halls.py
textures/pd/bronze
{
	qer_editorimage	textures/pd/bronze
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/pd/bronze
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/bronze_sheen
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.20 0.19 0.17 )
		tcGen environment
	}
}

textures/pd/bronze_round
{
	qer_editorimage	textures/pd/bronze
	q3map_nonplanar
	q3map_shadeAngle	70
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/pd/bronze
		blendFunc GL_DST_COLOR GL_ZERO
	}
	{
		map textures/pd/bronze_sheen
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.20 0.19 0.17 )
		tcGen environment
	}
}

textures/pd/sun1
{
	qer_editorimage	textures/pd/sun1
	surfaceparm	nonsolid
	surfaceparm	alphashadow
	surfaceparm	trans
	q3map_lightmapSampleSize	4
	{
		map textures/pd/sun1
		alphaFunc GE128
		depthWrite
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		depthFunc equal
	}
	{
		map textures/pd/bronze_sheen
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.28 0.28 0.28 )
		depthFunc equal
		tcGen environment
	}
}

textures/pd/sun2
{
	qer_editorimage	textures/pd/sun2
	surfaceparm	nonsolid
	surfaceparm	alphashadow
	surfaceparm	trans
	q3map_lightmapSampleSize	4
	{
		map textures/pd/sun2
		alphaFunc GE128
		depthWrite
	}
	{
		map $lightmap
		blendFunc GL_DST_COLOR GL_ZERO
		depthFunc equal
	}
	{
		map textures/pd/bronze_sheen
		blendFunc GL_ONE GL_ONE
		rgbGen const ( 0.28 0.28 0.28 )
		depthFunc equal
		tcGen environment
	}
}

// the banner of Empire Day (tools/empire/make_city.py), a little faded by the sun, calmer wind
textures/pd/banner
{
	qer_editorimage	textures/em/banner
	surfaceparm	nonsolid
	surfaceparm	nomarks
	surfaceparm	trans
	q3map_nolightmap
	cull	twosided
	deformVertexes	wave 180 sin 0 3 0 0.18
	{
		map textures/em/banner
		rgbGen const ( 0.95 0.90 0.86 )
	}
}

// furniture, payday/make_halls.py
textures/pd/oak
{
	qer_editorimage	textures/pd/oak
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/oak
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/oak_round
{
	qer_editorimage	textures/pd/oak
	q3map_nonplanar
	q3map_shadeAngle	70
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/oak
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/stripe
{
	qer_editorimage	textures/pd/stripe
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/stripe
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/stripe_round
{
	qer_editorimage	textures/pd/stripe
	q3map_nonplanar
	q3map_shadeAngle	70
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/stripe
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/parch_round
{
	qer_editorimage	textures/pd/parch
	q3map_nonplanar
	q3map_shadeAngle	70
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/parch
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/terra
{
	qer_editorimage	textures/pd/terra
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/terra
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/fruit
{
	qer_editorimage	textures/pd/fruit
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/fruit
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/jar1
{
	qer_editorimage	textures/pd/jar1
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/jar1
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/jar2
{
	qer_editorimage	textures/pd/jar2
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/jar2
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/sack
{
	qer_editorimage	textures/pd/parch
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/parch
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/scrolls
{
	qer_editorimage	textures/pd/scrolls
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/scrolls
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/scroll_open
{
	qer_editorimage	textures/pd/scroll_open
	surfaceparm	nonsolid
	polygonOffset
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/scroll_open
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/bronze_cup
{
	qer_editorimage	textures/pd/bronze
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	4
	{
		map $lightmap
	}
	{
		map textures/pd/bronze
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

// pieces of broken jars and olives (dv_jars.cpp)
gfx/pd/jar1
{
	cull	twosided
	{
		map textures/pd/jar1
		rgbGen vertex
	}
}

gfx/pd/jar2
{
	cull	twosided
	{
		map textures/pd/jar2
		rgbGen vertex
	}
}

gfx/pd/clay
{
	cull	twosided
	{
		map textures/pd/terra
		rgbGen vertex
	}
}

gfx/pd/olive
{
	cull	twosided
	{
		clampmap gfx/pd/olive
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

// flowers of the park, payday/make_flowers.py
models/pd/flowers
{
	qer_editorimage	models/pd/flowers
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	alphashadow
	surfaceparm	nomarks
	{
		map models/pd/flowers
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

models/pd/flowers_bed
{
	qer_editorimage	models/pd/flowers_bed
	cull	twosided
	surfaceparm	nonsolid
	surfaceparm	trans
	surfaceparm	nomarks
	{
		map models/pd/flowers_bed
		alphaFunc GE128
		depthWrite
		rgbGen vertex
	}
}

// the small round temple, payday/make_tholos.py
textures/pd/frieze
{
	qer_editorimage	textures/pd/frieze
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/pd/frieze
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/cornice
{
	qer_editorimage	textures/pd/cornice
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/pd/cornice
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/dome
{
	qer_editorimage	textures/pd/dome
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/pd/dome
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/coffer
{
	qer_editorimage	textures/pd/coffer
	q3map_lightmapSampleSize	8
	{
		map $lightmap
	}
	{
		map textures/pd/coffer
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

textures/pd/mos_c1
{
	qer_editorimage	textures/pd/mos_c1
	surfaceparm	nonsolid
	q3map_lightmapSampleSize	8
	polygonOffset
	{
		map $lightmap
	}
	{
		map textures/pd/mos_c1
		blendFunc GL_DST_COLOR GL_ZERO
	}
}

// stops only the player: the room behind the door of the bank
textures/pd/keepout
{
	surfaceparm nodraw
	surfaceparm nonsolid
	surfaceparm nonopaque
	surfaceparm playerclip
	surfaceparm trans
	surfaceparm nomarks
}
