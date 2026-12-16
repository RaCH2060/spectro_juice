//SPECTROPHOTOMETER
//rch

// camera holder


height_bottom = 3; //mm
height_opt_axis = 25 + height_bottom; //mm


//square guy
translate([0, (25+4)/2, height_opt_axis+11]){
rotate([180, 0, 0]){
rotate([0, -90, 0]){
union(){
difference(){
cube([25+4, 25+4, height_bottom+3]);
translate([0, 1.75, height_bottom]){cube([27, 25.5, 3]);
    };
translate([5+2, 0, height_bottom]){cube([10, 25+4, 3]);
    };
translate([4+2, 7+2, 0]){cube([21, 11, 3]);
    };
translate([12+2, 2+2, 0]){cube([13, 21, 3]);
    };
union(){ //screwholes
translate([9+2, 25+4-(2+2), 0]){cylinder(4, d = 2, $fn=3);
    }
translate([9+2, 2+2, 0]){cylinder(4, d = 2, $fn=3);
    }
};
};
translate([0, 1.75, height_bottom])cube([2, 25.5, 1]);
}
}
}
}


//tower
translate([-4, -1.5, 0]){
    cube([4, 4, height_opt_axis-17]);
}


//foot
translate([-8, -(45/2), 0]){



difference(){
//cross  
union(){
cube([8, 45, height_bottom]);
translate([-20+8, (45/2)-4, 0]){cube([20, 8, height_bottom]);}
};

//screws
union(){
translate([4, 4, -5]){cylinder(h=10, r=4/2); //screwholes need to be wider because we print sideways
};
translate([4, 45-4, -5]){cylinder(h=10, r=4/2);
}
}
}

}
