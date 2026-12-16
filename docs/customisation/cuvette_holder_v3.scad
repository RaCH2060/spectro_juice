//SPECTROPHOTOMETER
//rch

// cuvette holder


height_bottom = 3; //mm
height_opt_axis = 25 + height_bottom; //mm
//cuvette dimensions
width = 12.5;   //mm
length = 12.5;  //mm
height = 45;    //mm

//def cuvette
module cuvette(){
cube([width, length, height]);
}


difference(){
//rectangular guy
translate([-(width+4)/2, -(length+4)/2, height_bottom]){cube([width+4, length+4, height+5]);
};

//top for better grip
translate([-(width)/2, -(length+8)/2, height_bottom+height-8+5]){cube([width, length+8, 10]);
};

//slit for light
translate([-(width+10)/2, -(length-4)/2, height_opt_axis-7])cube([width+10, length-4, 14]);

//cuvette
translate([-width/2, -length/2, height_bottom+5]){cuvette();
}




}

//foot
translate([-(width+4)/2, -18, 0]){


difference(){
union(){
cube([width+4, 36, height_bottom]);
//translate([-(30-width-4)/2, 18-(width+4)/2, 0]){cube([30, width+4, height_bottom]);}
};

//screws
union(){
translate([(width+4)/2, 5, -5]){cylinder(h=10, r=3.5/2);
};
translate([(width+4)/2, 36-5, -5]){cylinder(h=10, r=3.5/2);
}
}

}

}
