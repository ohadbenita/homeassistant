// Parametric, nonmetallic enclosure for the 86 x 65 mm Zat receiver PCB.
// shortcut: noncritical component shapes in the preview are visual proxies, not vendor STEP models; replace them for a final photorealistic render.

$fn = 48;
part = 0; // 0=case preview, 1=base, 2=lid, 3=board preview

board_x = 86;
board_y = 65;
board_x_origin = 14;
board_t = 1.6;
board_z = 7;
lr22_socket_h = 8.5;
wall = 2.4;
floor_t = 2.4;
// Narrow right-side margin keeps the USB-C receptacle near its case opening.
left_margin = 3.3;
right_margin = 1.3;
front_back_margin = 3.3;
board_x0 = wall + left_margin - board_x_origin;
board_y0 = wall + front_back_margin;
case_x = wall * 2 + board_x + left_margin + right_margin;
case_y = wall * 2 + board_y + 2 * front_back_margin;
base_h = 26.2;
lid_t = 2.2;
lid_skirt_t = 1.4;
lid_skirt_h = 3.5;
lid_fit = 0.3;
support_xy = [[20,8],[90,8],[20,58],[90,58]];
screw_xy = [[8,5.7],[87,5.7],[8,70.7],[87,70.7]];
support_size = 6;
support_top = board_z + board_t + 0.4;
guide_top = board_z + board_t + 0.8;

sma_x = board_x0 + 31.4;
wifi_sma_x = board_x0 + 60;
sma_z = board_z + board_t + lr22_socket_h + 2.0;
wifi_sma_z = board_z + board_t + 8;
usb_y = board_y0 + 43.5;
// USB4105 port axis is 1.73 mm above the PCB surface.
usb_z = board_z + board_t + 1.73;

assert(board_x0 + board_x_origin > wall && board_x0 + board_x_origin + board_x < case_x - wall);
assert(board_y0 > wall && board_y0 + board_y < case_y - wall);
assert(wifi_sma_x > sma_x + 6.5/2 + 6.5/2, "Wi-Fi and LoRa antenna ports must be separated");
assert(abs(wifi_sma_x-8) > 8 && abs(wifi_sma_x-87) > 8, "Wi-Fi SMA must clear rear screw bosses");

module rounded_profile(w, h, r) {
  offset(r=r) square([w-2*r, h-2*r], center=true);
}

module front_cut(cx, cz, w, h, r=0.8) {
  translate([cx, wall+1, cz])
    rotate([90,0,0])
      linear_extrude(height=wall+2)
        rounded_profile(w, h, r);
}

module front_round_cut(cx, cz, d) {
  translate([cx, wall+1, cz])
    rotate([90,0,0])
      cylinder(h=wall+2, d=d);
}

module right_cut(cy, cz, w, h, r=0.6) {
  translate([case_x-wall-1, cy, cz])
    rotate([0,90,90])
      linear_extrude(height=wall+2)
        rounded_profile(w, h, r);
}

module back_round_cut(cx, cz, d) {
  translate([cx, case_y+1, cz])
    rotate([90,0,0]) cylinder(h=wall+2, d=d);
}

module outer_shell() {
  difference() {
    cube([case_x, case_y, base_h]);
    translate([wall, wall, floor_t])
      cube([case_x-2*wall, case_y-2*wall, base_h-floor_t+0.1]);
  }
}

module base() {
  difference() {
    union() {
      outer_shell();

      // Four corner-wall bosses keep the printed lid closed with M2.5 screws.
      for (p=screw_xy)
        translate([p[0],p[1],floor_t]) cylinder(h=base_h-floor_t, d=5.0);

      // PCB rests on insulating pads and is captured by the lid's four hold-downs.
      for (p=support_xy)
        translate([board_x0+p[0]-support_size/2, board_y0+p[1]-support_size/2, floor_t])
          cube([support_size, support_size, board_z-floor_t]);

      // Side and end guides locate the PCB without adding mounting holes to it.
      for (y=[board_y0+8, board_y0+48]) {
        translate([board_x0+board_x_origin-1.0, y, floor_t]) cube([0.8, 8, guide_top-floor_t]);
        translate([board_x0+board_x_origin+board_x+0.2, y, floor_t]) cube([0.8, 8, guide_top-floor_t]);
      }
      for (x=[board_x0+58, board_x0+78])
        translate([x-3, board_y0-1.5, floor_t]) cube([6, 1.2, guide_top-floor_t]);
      for (x=[board_x0+40, board_x0+70])
        translate([x-3, board_y0+board_y+0.3, floor_t]) cube([6, 1.2, guide_top-floor_t]);
    }

    // Blind pilot holes for common M2.5 self-tapping plastic screws.
    for (p=screw_xy)
      translate([p[0],p[1],floor_t]) cylinder(h=base_h-floor_t+0.1, d=1.8);

    // Round SMA bulkhead openings; retaining nuts clamp both connectors inside the case.
    front_round_cut(sma_x, sma_z, 6.5);
    back_round_cut(wifi_sma_x, wifi_sma_z, 6.5);

    // USB-C plug opening. The receptacle face sits several millimetres inboard of the case wall.
    right_cut(usb_y, usb_z, 10.8, 4.8, 0.7);
  }
}

module lid() {
  difference() {
    union() {
      cube([case_x, case_y, lid_t]);

      // A single side register keeps the lid aligned while leaving the USB side open.
      translate([wall+lid_fit, wall+lid_fit+3.5, -lid_skirt_h])
        cube([lid_skirt_t, case_y-2*(wall+lid_fit)-7, lid_skirt_h]);

      // These pads retain the PCB at clear areas along its lower half.
      for (p=support_xy)
        translate([board_x0+p[0]-support_size/2, board_y0+p[1]-support_size/2, support_top-base_h])
          cube([support_size, support_size, base_h-support_top]);
    }

    // Four lid clearance holes with shallow head recesses.
    for (p=screw_xy) {
      translate([p[0],p[1],-lid_skirt_h-0.1]) cylinder(h=lid_skirt_h+lid_t+0.2, d=2.8);
      translate([p[0],p[1],lid_t-0.9]) cylinder(h=1.0, d1=2.8, d2=4.8);
    }

    // Reset and boot remain accessible through the cover.
    for (x=[board_x0+52, board_x0+64])
      translate([x, board_y0+16, -0.1]) cylinder(h=lid_t+0.2, d=5.0);
  }
}

module board_plate() {
  color([0.08,0.32,0.20])
    translate([board_x_origin,0,0]) cube([board_x, board_y, board_t]);
}

module smd(x,y,w,h,z=0.8,c=[0.18,0.18,0.17]) {
  color(c)
    translate([x-w/2,y-h/2,board_t]) cube([w,h,z]);
}

module display_board() {
  translate([board_x0,board_y0,board_z]) {
    board_plate();

    // 1x7 socket and the separately installed DX-LR22 module.
    color([0.06,0.07,0.07])
      translate([31.4-17.78/2,36-1.27,board_t]) cube([17.78,2.54,lr22_socket_h]);
    color([0.035,0.20,0.11])
      translate([31.4-9,0.4,board_t+lr22_socket_h]) cube([18,35.6,1.0]);
    color([0.62,0.64,0.63])
      translate([31.4-7.6,0.4+6,board_t+lr22_socket_h+1.0]) cube([15.2,24,3.2]);

    // ESP32-WROOM-32UE shield/module proxy (external Wi-Fi antenna variant).
    color([0.025,0.16,0.09])
      translate([60-9,51.85-9.6,board_t]) cube([18,19.2,1.1]);
    color([0.68,0.69,0.66])
      translate([60-8.2,51.85-5.8,board_t+1.1]) cube([16.4,11.6,1.8]);
    color([0.12,0.13,0.14])
      translate([60,51.85+8.1,board_t+2.2]) cylinder(h=1.0,d=3.0);

    // USB-C receptacle proxy at the right PCB edge.
    color([0.65,0.67,0.69])
      translate([95-3.675,43.5-4.47,board_t]) cube([7.35,8.94,3.31]);
    color([0.05,0.055,0.06])
      translate([98.1,43.5-3.4,board_t+0.45]) cube([0.15,6.8,2.4]);

    // Boot and reset switches.
    for (x=[52,64]) {
      color([0.07,0.08,0.08])
        translate([x-3,13,board_t]) cube([6,6,4.4]);
      color([0.75,0.76,0.74])
        translate([x-1.7,14.3,board_t+4.4]) cube([3.4,3.4,1.0]);
    }

    // SMD passives from the board placement file; package bodies are visual approximations.
    for (p=[
      [41,52,2.0,1.25,0.8],[48,55,2.0,1.25,0.8],[74,59.5,2.0,1.25,0.8],
      [78,59.5,2.0,1.25,0.8],[47,38.5,2.0,1.25,0.8],[78,56,2.0,1.25,0.8],
      [86.5,19.5,2.0,1.25,0.8],[47,43.5,2.0,1.25,0.8],
      [73,56.5,2.0,1.25,0.8],[48.5,48.5,2.0,1.25,0.8],
      [88,40,1.25,2.0,0.8],[88,44,1.25,2.0,0.8],[43,38.5,3.2,2.5,1.1],
      [43,43.5,3.2,2.5,1.1],
      [88,30,2.9,1.6,1.0],[45,52,3.0,1.6,1.2],[80,24,9.9,3.9,1.8],
      [47.5,28,5.2,2.2,1.0]
    ])
      smd(p[0],p[1],p[2],p[3],p[4],p[2]>4 ? [0.12,0.13,0.13] : [0.72,0.68,0.56]);
  }
}

module lora_antenna_preview() {
  // SMA female bulkhead is held by its inside nut; an SMA male pigtail connects the LR22.
  lora_module_sma = [sma_x, board_y0+0.4, sma_z];
  lora_bulkhead_tail = [sma_x, wall+4.3, sma_z];
  color([0.08,0.08,0.09]) cable_link(lora_module_sma, lora_bulkhead_tail);
  color([0.73,0.62,0.34])
    translate([sma_x,wall+4.8,sma_z]) rotate([90,0,0]) cylinder(h=7.8,d=6.2);
  color([0.68,0.69,0.70])
    translate([sma_x,wall+1.2,sma_z]) rotate([90,0,0]) cylinder(h=1.2,d=9.5);
  color([0.08,0.085,0.09])
    translate([sma_x,-2.5,sma_z]) rotate([90,0,0]) cylinder(h=58,d=3.2);
}

module cable_link(a, b) {
  hull() {
    translate(a) sphere(d=1.4);
    translate(b) sphere(d=1.4);
  }
}

module wifi_cable_preview() {
  p0 = [board_x0+60, board_y0+59.95, board_z+board_t+2.8];
  p1 = [board_x0+60, board_y0+63, board_z+board_t+2.8];
  p2 = [wifi_sma_x, case_y-wall-2, wifi_sma_z];
  color([0.08,0.08,0.09]) {
    cable_link(p0,p1);
    cable_link(p1,p2);
  }
  color([0.72,0.61,0.34])
    translate([wifi_sma_x,case_y-wall-1.0,wifi_sma_z]) rotate([-90,0,0]) cylinder(h=5.4,d=6.35);
  color([0.68,0.69,0.70])
    translate([wifi_sma_x,case_y-wall-1.2,wifi_sma_z]) rotate([-90,0,0]) cylinder(h=1.2,d=9.5);
  color([0.08,0.085,0.09])
    translate([wifi_sma_x,case_y+2.0,wifi_sma_z]) rotate([-90,0,0]) cylinder(h=58,d=3.2);
}

module preview() {
  color([0.74,0.76,0.78]) base();
  display_board();
  lora_antenna_preview();
  wifi_cable_preview();
  color([0.83,0.84,0.85])
    translate([case_x+90,0,base_h+lid_t+12]) lid();
}

if (part == 1) base();
else if (part == 2) lid();
else if (part == 3) {
  display_board();
  lora_antenna_preview();
  wifi_cable_preview();
}
else preview();
