// Compact enclosure for the plug-in ESP32 DevKit Zat V2 shields.
// shortcut: DevKit, LR22, cable and SMA shapes in the preview are dimensional proxies; verify the selected DevKit and bulkhead pigtails with a first print.

$fn = 64;
variant = 0; // 0=receiver, 1=transmitter
part = 0;    // 0=assembly preview, 1=base, 2=lid

tx = variant == 1;
board_x = tx ? 75 : 56;
board_y = 61;
board_t = 1.6;
board_z = 7;
socket_h = 8.5;
wall = 2.4;
floor_t = 2.4;
left_margin = 3.3;
right_margin = 1.5;
front_margin = 3.3;
back_margin = 3.3;
board_x0 = wall + left_margin;
board_y0 = wall + front_margin;
case_x = 2*wall + board_x + left_margin + right_margin;
case_y = 2*wall + board_y + front_margin + back_margin;
base_h = 26.2;
lid_t = 2.2;
lid_skirt_t = 1.4;
lid_skirt_h = 3.5;
lid_fit = 0.3;
support_size = 6;
support_top = board_z + board_t + 0.4;
guide_top = board_z + board_t + 0.8;
support_xy = tx ? [[21,4],[70,4],[5,57],[70,57]] : [[5,4],[52,4],[5,57],[52,57]];
screw_xy = [[3.2,3.2],[case_x-3.2,3.2],[3.2,case_y-3.2],[case_x-3.2,case_y-3.2]];
lora_y = board_y0 + 45.75;
sma_z = board_z + board_t + socket_h + 2;
wifi_sma_x = board_x0 + 10.5;
usb_y = board_y0 + 20;
usb_z = board_z + board_t + socket_h + 1.73;
rj12_x = board_x0 + 12.5;
rj12_z = board_z + board_t + 14.5/2;

assert(board_x0 + board_x < case_x - wall);
assert(board_y0 + board_y < case_y - wall);
assert(abs(wifi_sma_x-3.2) > 8, "Wi-Fi SMA nut must clear the rear-left case screw");

module rounded_profile(w,h,r) {
  offset(r=r) square([w-2*r,h-2*r],center=true);
}

module front_cut(cx,cz,w,h,r=0.8) {
  translate([cx,wall+1,cz]) rotate([90,0,0])
    linear_extrude(height=wall+2) rounded_profile(w,h,r);
}

module left_round_cut(cy,cz,d=6.5) {
  translate([-1,cy,cz]) rotate([0,90,0]) cylinder(h=wall+2,d=d);
}

module back_round_cut(cx,cz,d=6.5) {
  translate([cx,case_y+1,cz]) rotate([90,0,0]) cylinder(h=wall+2,d=d);
}

module right_usb_cut(cy,cz,w=10.8,h=4.8) {
  translate([case_x-wall-1,cy,cz]) rotate([0,90,0])
    linear_extrude(height=wall+2) rounded_profile(h,w,0.6);
}

module outer_shell() {
  difference() {
    cube([case_x,case_y,base_h]);
    translate([wall,wall,floor_t])
      cube([case_x-2*wall,case_y-2*wall,base_h-floor_t+0.1]);
  }
}

module base() {
  difference() {
    union() {
      outer_shell();

      for (p=screw_xy)
        translate([p[0],p[1],floor_t]) cylinder(h=base_h-floor_t,d=5);

      for (p=support_xy)
        translate([board_x0+p[0]-support_size/2,board_y0+p[1]-support_size/2,floor_t])
          cube([support_size,support_size,board_z-floor_t]);

      for (y=[board_y0+16,board_y0+44]) {
        translate([board_x0-1,y,floor_t]) cube([0.8,8,guide_top-floor_t]);
        translate([board_x0+board_x+0.2,y,floor_t]) cube([0.8,8,guide_top-floor_t]);
      }
    }

    for (p=screw_xy)
      translate([p[0],p[1],floor_t-0.1]) cylinder(h=base_h-floor_t+0.2,d=1.8);

    // Panel-mount SMA bulkhead for the LR22 external antenna.
    left_round_cut(lora_y,sma_z);

    if (!tx) {
      // Second bulkhead is for the ESP32-WROOM-32U Wi-Fi pigtail.
      back_round_cut(wifi_sma_x,sma_z);
    } else {
      front_cut(rj12_x,rj12_z,13.2,15.5,1.0);
    }

    // USB-C opening aligns to the USB end of the installed DevKit.
    right_usb_cut(usb_y,usb_z);
  }
}

module lid() {
  difference() {
    union() {
      cube([case_x,case_y,lid_t]);

      // Register on the left side; the USB opening side stays unobstructed.
      translate([wall+lid_fit,wall+lid_fit+3.5,lid_t])
        cube([lid_skirt_t,case_y-2*(wall+lid_fit)-7,lid_skirt_h]);

      for (p=support_xy)
        translate([board_x0+p[0]-support_size/2,board_y0+p[1]-support_size/2,lid_t])
          cube([support_size,support_size,base_h-support_top]);
    }

    for (p=screw_xy) {
      translate([p[0],p[1],-0.1]) cylinder(h=lid_t+0.2,d=2.8);
      translate([p[0],p[1],lid_t-0.9]) cylinder(h=1.0,d1=2.8,d2=4.8);
    }
  }
}

module board_preview() {
  color([0.08,0.32,0.20]) translate([board_x0,board_y0,board_z]) cube([board_x,board_y,board_t]);

  // Carrier sockets and attached ESP32 DevKit proxy.
  for (y=[7.54,32.94])
    color([0.06,0.07,0.07]) translate([board_x0+(tx?62.78:45.78)-35.56,y+board_y0-1.27,board_z+board_t]) cube([38.1,2.54,socket_h]);

  color([0.035,0.20,0.11])
    translate([board_x0+(tx?20:3),board_y0+5,board_z+board_t+socket_h]) cube([50,30,1.6]);
  color([0.68,0.69,0.66])
    translate([board_x0+(tx?33:16),board_y0+11,board_z+board_t+socket_h+1.6]) cube([18,18,1.8]);

  // DX-LR22 module, rotated so its SMA end remains inside the shield outline.
  color([0.035,0.20,0.11])
    translate([board_x0+0.4,board_y0+36.75,board_z+board_t+socket_h]) cube([35.2,18,1.0]);
  color([0.62,0.64,0.63])
    translate([board_x0+6.4,board_y0+42.75,board_z+board_t+socket_h+1]) cube([24,6,3.2]);

  if (tx) {
    color([0.07,0.08,0.08])
      translate([board_x0+12.5-8.65,board_y0+0.4,board_z+board_t]) cube([12.2,13.0,14.5]);
  }

  // Small parts shown as scale proxies to help judge the enclosure volume.
  for (p=tx?[[24,26,4.5,2.8,1.8],[42,39.2,3.2,2.5,1.1],[48,39.2,3.2,2.5,1.1],[54,39.7,2,1.25,0.8]]:[[42,39.2,3.2,2.5,1.1],[48,39.2,3.2,2.5,1.1],[54,39.7,2,1.25,0.8]])
    color([0.7,0.68,0.56])
      translate([board_x0+p[0]-p[2]/2,board_y0+p[1]-p[3]/2,board_z+board_t]) cube([p[2],p[3],p[4]]);
}

module antenna_left() {
  // Bulkhead barrel crosses the wall; its retaining nut sits inside the case.
  color([0.72,0.61,0.34])
    translate([-1.5,lora_y,sma_z]) rotate([0,90,0]) cylinder(h=5.4,d=6.2);
  color([0.68,0.69,0.70])
    translate([2.4,lora_y,sma_z]) rotate([0,90,0]) cylinder(h=1.2,d=9.5);
  color([0.08,0.085,0.09])
    translate([-58,lora_y,sma_z]) rotate([0,90,0]) cylinder(h=56.5,d=3.2);
  color([0.08,0.085,0.09])
    translate([3.9,lora_y,sma_z]) rotate([0,90,0]) cylinder(h=5,d=2.2);
}

module antenna_back() {
  color([0.72,0.61,0.34])
    translate([wifi_sma_x,case_y-4.9,sma_z]) rotate([-90,0,0]) cylinder(h=5.4,d=6.2);
  color([0.68,0.69,0.70])
    translate([wifi_sma_x,case_y-3.6,sma_z]) rotate([-90,0,0]) cylinder(h=1.2,d=9.5);
  color([0.08,0.085,0.09])
    translate([wifi_sma_x,case_y+0.5,sma_z]) rotate([-90,0,0]) cylinder(h=58,d=3.2);
  color([0.08,0.085,0.09])
    translate([wifi_sma_x,case_y-4.9,sma_z]) rotate([90,0,0]) cylinder(h=42,d=2.2);
}

module assembly_preview() {
  color([0.74,0.76,0.78]) base();
  board_preview();
  antenna_left();
  if (!tx) antenna_back();
  color([0.83,0.84,0.85])
    translate([case_x+15,0,base_h+lid_t]) rotate([180,0,0]) lid();
}

if (part==1) base();
else if (part==2) lid();
else assembly_preview();
