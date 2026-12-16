//SPECTROPHOTOMETER
//rch

//platform

height_bottom = 3; //mm
height_feet = 8; //mm
thickness_border = 2; //mm
H = 120; //mm
W = 210; //mm

//def nutholder
module nutholder(x, y, r){ //if r=0, then opening on left, if r=1, then opening on the right
translate([x-4, -y-4, height_bottom]){
    difference(){cube([8, 8, height_feet]);
    translate([0+r, 0.5, 0]){cube([7, 7, 4]);}
}
}    
}

//def screwholder
module screwholder(x, y){
    translate([x, -y, height_bottom]){difference(){
    cylinder(height_feet, d=6, $fn = 100);
    cylinder(height_feet, d=2, $fn = 3);
    }
}
}

//def side nutholder
module side_nutholder(x, y, turn){
    translate([x, y-4, height_bottom]){
    rotate([0, 0, turn]){
    difference(){cube([5, 8, height_feet]);
    translate([0, 0.5, 1]){cube([3, 7, height_feet]);}
}
}
}   
}

module screwhole(x, y){
    translate([x, -y, 0]){cylinder(h=height_bottom+height_feet+5, r=3.5/2, $fn = 100);}
}


difference(){

union(){ //platform + nut holders

translate([-thickness_border-13, -thickness_border-H+25, 0]){

difference(){ //platform
    
cube([W+2*thickness_border, H+2*thickness_border, height_bottom+height_feet]);
;   
    
translate([thickness_border, thickness_border, height_bottom]){cube([W, H, height_feet]);
    cylinder(h=0.01, r=3.5/2, $fn = 100);
    }
}

}

//nut holders

//nutholders for LED
nutholder(0, -11, 1);
nutholder(0, 11, 1);

//nutholders for cuvette
nutholder(26.71, -13, 0);
nutholder(26.71, 13, 0);

//nutholders for pinhole
nutholder(54.80, -11, 0);
nutholder(54.80, 11, 0);

//nutholders for collimating lens
nutholder(104.8, -11, 0);
nutholder(104.8, 11, 0);

//nutholders for diffraction grating
nutholder(118.12, -2.2, 1);
nutholder(156.47, 2.2, 0);
nutholder(120.03, 8.63, 1);
nutholder(154.55, -8.63, 0);

//nutholders for focusing lens
translate([(155.83-4), (-26.03-4), height_bottom]){
    difference(){cube([8, 8, height_feet]);
    translate([0.5, 1, 0]){cube([7, 7, 4]);}
}
}
translate([(168.26-4), (-7.87-4), height_bottom]){
    difference(){cube([8, 8, height_feet]);
    translate([0.5, 1, 0]){cube([7, 7, 4]);}
}
}
//nutholders for camera
nutholder(163.14, 40.12, 1);
nutholder(184.05, 9.59, 1);

//screwholders for Raspberry Pi
screwholder(6.5, 33.5);
screwholder(64.5, 33.5);
screwholder(6.5, 82.5);
screwholder(64.5, 82.5);

//side nutholders
side_nutholder(0-4, 25+4, -90); //coordinates: -4, 25
side_nutholder(184-4, 25+4, -90); //184-4, 25

side_nutholder(197, 12+4, 180); //197, 12
side_nutholder(197, -78+4+4, 180); //197, -78

side_nutholder(197-8, -95+4, 90); //197-4, -95
side_nutholder(140-8, -95+4, 90); //100-4, -95

side_nutholder(-13, -78, 0); //-13, -78
}


//screw holes vertical

//LED
screwhole(0, -11);
screwhole(0, 11);

//cuvette
screwhole(26.71, -13);
screwhole(26.71, 13);

//pinhole
screwhole(54.8, -11);
screwhole(54.8, 11);

//collimating lens
screwhole(104.8, -11);
screwhole(104.8, 11);

//diffraction grating
screwhole(118.12, -2.2);
screwhole(156.47, 2.2);
screwhole(120.03, 8.63);
screwhole(154.55, -8.63);

//focusing lens
screwhole(155.83, 26.03);
screwhole(168.26, 7.87);

//camera
screwhole(163.14, 40.12);
screwhole(184.05, 9.59);

//screw holes horizontal (side)

translate([0, 25+thickness_border, height_bottom + height_feet/2]){rotate([90, 0, 0]){cylinder(h=10, r=4/2, $fn = 100);}} //side screwhole1
translate([184, 25+thickness_border, height_bottom + height_feet/2]){rotate([90, 0, 0]){cylinder(h=10, r=4/2, $fn = 100);}} 

translate([197-thickness_border-4, 12-4, height_bottom + height_feet/2]){rotate([0, 90, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 
translate([197-thickness_border-4, -78, height_bottom + height_feet/2]){rotate([0, 90, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 

translate([197-10-thickness_border, -90+thickness_border, height_bottom + height_feet/2]){rotate([90, 0, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 
translate([140-10-thickness_border, -90+thickness_border, height_bottom + height_feet/2]){rotate([90, 0, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 

translate([-13-thickness_border, -78, height_bottom + height_feet/2]){rotate([0, 90, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 

}