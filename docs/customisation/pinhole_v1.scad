//SPECTROPHOTOMETER
//rch

// pinhole


diam_lens = 12.7; //mm

difference(){
cylinder(1, r=diam_lens/2, $fn=100);
cylinder(1, r=1, $fn=100);
}