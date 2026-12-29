# Masking
Luminance diagonal wipe 6 frames: edge=xx*.65+yy*.35; grey=prev/255; mask=clip((edge+.35*grey+1.05-(i+1)*.40)*10,0,1); GaussianBlur 11x11 sigma2; weighted composite.
Weakest area in past edits: no rotoscope/tracking/parallax. Upgrade path SAM2 temporal segmentation + edge refine + motion-comp, reject chatter/floating cutouts, match grain/blur/light.
