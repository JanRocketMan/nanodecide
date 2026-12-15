// ACX750 first blink: LED 0 and LED 1 toggle in turn, about every 0.67 s at 50 MHz.
// The LEDs are in opposite states, so one is always on, whatever the LED polarity.
module top(input wire clk, output wire [1:0] led);
    reg [24:0] count = 0;
    always @(posedge clk) count <= count + 1;
    assign led = {count[24], ~count[24]};
endmodule
