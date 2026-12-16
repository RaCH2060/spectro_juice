//SPECTROPHOTOMETER
//rch

// lens holder
// small version


height_bottom = 3; //mm
height_opt_axis = 25 + height_bottom; //mm
diam_lens = 12.7 + 1.5; //mm (1.5 is wiggle room)
width_lens = 3.5; //mm


//holder

translate([-(width_lens+2)/2, -(diam_lens/2), height_opt_axis+0.6]){rotate([75, 0, 0]){cube([width_lens+2, 4, 0.5]);}
}
translate([-(width_lens+2)/2, -(diam_lens/2)-0.5, height_opt_axis]){cube([width_lens+2, 0.5, 1]);
}
translate([+(width_lens+2)/2, (diam_lens/2), height_opt_axis+0.6]){rotate([75, 0, 180]){cube([width_lens+2, 4, 0.5]);}
}
translate([-(width_lens+2)/2, (diam_lens/2), height_opt_axis]){cube([width_lens+2, 0.5, 1]);
}


difference(){
//round part
union(){
difference(){
union(){translate([-(width_lens+2)/2, 0, height_opt_axis]){rotate([0, 90, 0]){cylinder(width_lens+2, r=diam_lens/2 + 1, $fn=100);}}
//connection tower to holder
hull(){
translate([-(width_lens+2)/2, -(width_lens+2)/2, 15]){cube([width_lens+2, width_lens+2, 1]);
};
translate([-(width_lens+2)/2, -diam_lens/2-1, height_opt_axis-2]){cube([width_lens+2, diam_lens+2, 1]);
}
}
}
translate([-(width_lens+2)/2, 0, height_opt_axis]){rotate([0, 90, 0]){translate([0, 0, 1]){cylinder(width_lens, r=diam_lens/2, $fn=100);} //space for pinhole or diaphragm
cylinder(width_lens+2, r=diam_lens/2 - 1, $fn=100);
}
}
translate([-10, -10, height_opt_axis]){cube(20);
}
}
};

}






//tower
translate([-(width_lens+2)/2, -(width_lens+2)/2, 0]){
    cube([width_lens+2, width_lens+2, height_opt_axis-diam_lens/2]);
}


//foot
translate([-4, -15, 0]){


union(){
difference(){
//cross  
union(){
cube([8, 30, height_bottom]);
//translate([-10+4, +15-4, 0]){cube([20, 8, height_bottom]);};
};

//screws
union(){
translate([4, 4, -5]){cylinder(h=10, r=3.5/2);
};
translate([4, 30-4, -5]){cylinder(h=10, r=3.5/2);
}
}
}

}
}