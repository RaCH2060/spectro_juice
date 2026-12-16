//SPECTROPHOTOMETER
//rch

// illumination holder


height_bottom = 3; //mm
height_opt_axis = 25 + height_bottom; //mm
diam_diffuser = 14; //mm


//round part
difference(){
union(){translate([-1.5, 0, height_opt_axis]){rotate([0, 90, 0]){cylinder(3, r=diam_diffuser/2, $fn=100);}}
//connection tower to holder
hull(){
translate([-1.5, -1.5, 15]){cube([3, 3, 1]);
};
translate([-1.5, -diam_diffuser/2, height_opt_axis-2]){cube([3, diam_diffuser, 1]);
}
}
};
translate([-1.5, 0, height_opt_axis]){rotate([0, 90, 0]){cylinder(3, r=3.5, $fn=100);
    translate([0, -5, 0]){cylinder(4, d = 2, $fn=3);}
    translate([0, 5, 0]){cylinder(4, d = 2, $fn=3);}
    }}
}

//tower
translate([-1.5, -1.5, 0]){
    cube([3, 3, height_opt_axis-diam_diffuser/2]);
}


//foot
translate([-1.5, -15, 0]){



difference(){
//cross  
union(){
cube([8, 30, height_bottom]);
//translate([-6, 0, 0]){cube([20, 8, height_bottom]);}
//translate([-6, 30-8, 0]){cube([20, 8, height_bottom]);}
};

//screws
union(){
translate([4, 4, -5]){cylinder(h=10, r=4/2);   //screwholes need to be wider because we print sideways
};
translate([4, 30-4, -5]){cylinder(h=10, r=4/2);
}
}
}

}