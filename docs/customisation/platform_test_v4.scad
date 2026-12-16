//SPECTROPHOTOMETER
//rch

// test platform


height_bottom = 3; //mm
height_feet = 8; //mm
thickness_border = 2; //mm

//plate
difference(){


union(){

difference(){
    
minkowski(){cube([20+2*thickness_border, 40+2*thickness_border, height_bottom+height_feet]);
cylinder(h=0.01, r=3.5/2, $fn = 100);
};   
    
translate([thickness_border, thickness_border, height_bottom]){minkowski(){cube([20, 40, height_feet]);
    cylinder(h=0.01, r=3.5/2, $fn = 100);
    }}
}

//nutholder for screwhole1
translate([15-4, 10-4, height_bottom]){
    difference(){cube([8, 8, height_feet]);
    translate([0, 0.5, 0]){cube([7, 7, 4]);}
}
}

//nutholder for screwhole2
translate([15-4, 10+22-4, height_bottom]){
    difference(){cube([8, 8, height_feet]);
    translate([0, 0.5, 0]){cube([7, 7, 4]);}
}
}
    
//nutholder for side screwhole1
translate([0, 15-4, height_bottom]){
    difference(){cube([5, 8, height_feet]);
    translate([0, 0.5, 1]){cube([3, 7, height_feet]);}
}
}

}


    
translate([15, 10, 0]){cylinder(h=height_bottom+height_feet+5, r=3.5/2, $fn = 100);} //screwhole1
translate([15, 10+22, 0]){cylinder(h=height_bottom+height_feet+5, r=3.5/2, $fn = 100);} //screwhole2


translate([-thickness_border, 15, height_bottom + height_feet/2]){rotate([0, 90, 0]){cylinder(h=10, r=4/2, $fn = 100);}} //side screwhole1

}


