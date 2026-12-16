//SPECTROPHOTOMETER
//rch

// diffraction grating holder

width_card = 1; //mm
height_bottom = 3; //mm

difference(){

//platform

union(){
cube([2*8+2*1+width_card, 45, height_bottom]);

translate([8.5, 0, height_bottom]){
cube([1, 45, 8]);
}

translate([8.5+1+width_card, 0, height_bottom]){
cube([1, 45, 8]);
}
};

//screws

union(){
translate([4, 4, -5]){cylinder(h=10, r=3.5/2);
}

translate([4, 45-4, -5]){cylinder(h=10, r=3.5/2);
}

translate([2*8+2*1+width_card-4, 45-4, -5]){cylinder(h=10, r=3.5/2);
}

translate([2*8+2*1+width_card-4, 4, -5]){cylinder(h=10, r=3.5/2);
}
}

}
