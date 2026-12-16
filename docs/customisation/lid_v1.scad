//SPECTROPHOTOMETER
//rch

//lid

height_bottom = 3; //mm
height_feet = 8; //mm
thickness_border = 2; //mm
H = 120; //mm
W = 210; //mm
wiggle_room = 1; //mm
cuvette_height = 45;    //mm

total_height = height_bottom+2*height_feet+cuvette_height+5+10; //mm

difference(){
//between main part+cuvette_hole+charger_hole and the screwholes

translate([-2*thickness_border-13-wiggle_room/2, -2*thickness_border-H+25-wiggle_room/2, 0]){
//so that it matches the platform and the screwhole coordinates align
    
difference(){

union(){
//box
difference(){ //main part
    
cube([W+4*thickness_border+wiggle_room, H+4*thickness_border+wiggle_room, total_height]);  
    
translate([thickness_border, thickness_border, 0]){cube([W+2*thickness_border+wiggle_room, H+2*thickness_border+wiggle_room, total_height-height_bottom]);}

}
}

//hole for cuvette
translate([13+26.71+2*thickness_border+wiggle_room/2-(30/2), 95+2*thickness_border+wiggle_room/2-(50/2), total_height-height_bottom]){
    //13 is distance to origin, 26.71 is distance to center cuvette
    //95 is distance to optical axis
    cube([30, 50, height_bottom]);} 
    
//hole for charger
translate([13+6.5+2*thickness_border+wiggle_room/2, 0, height_bottom+height_feet+10]){
    //6.5 is distance to origin
    cube([15, thickness_border, 10]);
}

}
}

//screw holes horizontal (side)

translate([0, 30, height_bottom + height_feet/2]){rotate([90, 0, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 
translate([184, 30, height_bottom + height_feet/2]){rotate([90, 0, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 

translate([197-thickness_border-4, 12-4, height_bottom + height_feet/2]){rotate([0, 90, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 
translate([197-thickness_border-4, -78, height_bottom + height_feet/2]){rotate([0, 90, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 

translate([197-10-thickness_border, -90+thickness_border, height_bottom + height_feet/2]){rotate([90, 0, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 
translate([140-10-thickness_border, -90+thickness_border, height_bottom + height_feet/2]){rotate([90, 0, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 

translate([-18, -78, height_bottom + height_feet/2]){rotate([0, 90, 0]){cylinder(h=20, r=4/2, $fn = 100);}} 

}
