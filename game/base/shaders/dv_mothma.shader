models/players/dv_mothma/skin
{
	{
		map models/players/dv_mothma/skin.jpg
		rgbGen lightingDiffuse
	}
	{
		map models/players/dv_mothma/skin_g.jpg
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingDiffuse
		alphaGen lightingSpecular
	}
}

models/players/dv_mothma/gear
{
	cull disable
	{
		map models/players/dv_mothma/gear.jpg
		rgbGen lightingDiffuse
	}
	{
		map models/players/dv_mothma/gear_g.jpg
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingDiffuse
		alphaGen lightingSpecular
	}
}

models/players/dv_mothma/hair
{
	cull disable
	{
		map models/players/dv_mothma/hair.png
		alphaFunc GE128
		depthWrite
		rgbGen lightingDiffuse
	}
}

models/players/dv_mothma/eye
{
	{
		map models/players/dv_mothma/eye.jpg
		rgbGen lightingDiffuse
	}
	{
		map models/players/dv_mothma/eye_g.jpg
		blendFunc GL_SRC_ALPHA GL_ONE
		rgbGen lightingDiffuse
		alphaGen lightingSpecular
	}
}

models/players/dv_mothma/lash
{
	cull disable
	{
		map models/players/dv_mothma/lash.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
	}
}

models/players/dv_mothma/brow
{
	cull disable
	{
		map models/players/dv_mothma/brow.png
		blendFunc GL_SRC_ALPHA GL_ONE_MINUS_SRC_ALPHA
		rgbGen lightingDiffuse
	}
}

